"""Video translator entrypoint."""

import argparse
import inspect
import logging
import os
import subprocess
import sys
from datetime import datetime
from importlib import import_module
from pathlib import Path
from typing import List, Tuple

# Add project root to Python path when running as a module/script directly.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def setup_logging() -> None:
    """Configure application logging."""
    log_dir = Path.home() / ".video_translator" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    log_file = log_dir / f"video_translator_{datetime.now().strftime('%Y%m%d')}.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )


def _patch_moviepy_deprecated_version_of() -> bool:
    """Patch moviepy.tools.deprecated_version_of for mixed installations."""
    try:
        tools = import_module("moviepy.tools")
    except Exception:
        return False

    fn = getattr(tools, "deprecated_version_of", None)
    if not callable(fn):
        return False

    signature = inspect.signature(fn)
    if "old_name" not in signature.parameters or "oldname" in signature.parameters:
        return False

    def _compat(f, oldname=None, newname=None, old_name=None):
        if old_name is None:
            old_name = oldname
        return fn(f, old_name)

    tools.deprecated_version_of = _compat
    return True


def _moviepy_is_healthy() -> bool:
    """Check whether moviepy.editor can be imported cleanly."""
    try:
        import_module("moviepy.editor")
        return True
    except Exception as exc:
        message = str(exc)
        if "deprecated_version_of() got an unexpected keyword argument 'oldname'" in message:
            if _patch_moviepy_deprecated_version_of():
                try:
                    import_module("moviepy.editor")
                    return True
                except Exception:
                    return False
        return False


def _decorator_is_compatible() -> bool:
    """Moviepy 1.x requires decorator major version below 5."""
    try:
        decorator = import_module("decorator")
        major = int(str(decorator.__version__).split(".")[0])
        return major < 5
    except Exception:
        return False


def check_dependencies() -> List[Tuple[str, List[str]]]:
    """Return missing dependencies as (display_name, pip_install_specs)."""
    required_packages = [
        ("openai", "openai", ["openai"]),
        ("moviepy", "moviepy.editor", ["moviepy==1.0.3", "decorator<5"]),
        ("pydub", "pydub", ["pydub"]),
        ("speechrecognition", "speech_recognition", ["speechrecognition"]),
        ("pysrt", "pysrt", ["pysrt"]),
        ("Pillow", "PIL", ["Pillow"]),
        ("decorator", "decorator", ["decorator<5"]),
    ]

    missing_packages: List[Tuple[str, List[str]]] = []
    for display_name, import_name, install_spec in required_packages:
        if display_name == "moviepy":
            is_ok = _moviepy_is_healthy()
        elif display_name == "decorator":
            is_ok = _decorator_is_compatible()
        else:
            try:
                import_module(import_name)
                is_ok = True
            except ImportError:
                is_ok = False

        if not is_ok:
            missing_packages.append((display_name, install_spec))

    return missing_packages


def install_dependencies(missing_packages: List[Tuple[str, List[str]]]) -> bool:
    """Install missing dependencies."""
    if not missing_packages:
        return True

    missing_names = [name for name, _ in missing_packages]
    print(f"Missing dependencies: {', '.join(missing_names)}")
    response = input("Install automatically? (y/n): ").strip().lower()

    if response != "y":
        print("Please install dependencies manually: pip install -r requirements.txt")
        return False

    try:
        for display_name, install_specs in missing_packages:
            print(f"Installing {display_name}...")
            if display_name == "moviepy":
                subprocess.run(
                    [sys.executable, "-m", "pip", "uninstall", "-y", "moviepy"],
                    check=False,
                )
                cmd = [sys.executable, "-m", "pip", "install", "--upgrade", "--force-reinstall"]
            else:
                cmd = [sys.executable, "-m", "pip", "install"]

            cmd.extend(install_specs)
            subprocess.check_call(cmd)

        print("Dependency installation completed.")
        return True
    except Exception as exc:
        print(f"Dependency installation failed: {exc}")
        print("Please run manually: pip install -r requirements.txt")
        return False


def main() -> None:
    """GUI entrypoint."""
    print("=" * 60)
    print("Video Translator v1.0.0")
    print("Local video translation tool based on DeepSeek API")
    print("=" * 60)
    print()

    missing = check_dependencies()
    if missing and not install_dependencies(missing):
        print("Dependency check failed. Exiting.")
        input("Press Enter to exit...")
        return
    if missing:
        missing = check_dependencies()
        if missing:
            print("Dependencies are still inconsistent after installation.")
            print("Please run: pip install --upgrade --force-reinstall moviepy==1.0.3 decorator<5")
            input("Press Enter to exit...")
            return

    setup_logging()
    logger = logging.getLogger(__name__)

    try:
        try:
            from .gui import main as gui_main
        except ImportError:
            from src.gui import main as gui_main

        print("Starting GUI...")
        print("Tip: configure DeepSeek API key before first use.")
        print()
        gui_main()

    except ImportError as exc:
        logger.error("Module import failed: %s", exc)
        print(f"Error: {exc}")
        print("Please make sure all dependencies are installed correctly.")
        input("Press Enter to exit...")
    except Exception as exc:
        logger.error("Runtime error: %s", exc, exc_info=True)
        print(f"Runtime error: {exc}")
        input("Press Enter to exit...")


def cli_main() -> int:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description="Video translator")
    parser.add_argument("video", help="Video file path", nargs="?")
    parser.add_argument("--output", "-o", help="Output directory")
    parser.add_argument("--api-key", "-k", help="DeepSeek API key")
    parser.add_argument("--source", "-s", default="auto", help="Source language")
    parser.add_argument("--target", "-t", default="zh", help="Target language")
    parser.add_argument("--no-gui", action="store_true", help="Run without GUI")

    args = parser.parse_args()

    if args.no_gui and args.video:
        try:
            from .controller import VideoTranslationController
        except ImportError:
            from src.controller import VideoTranslationController

        controller = VideoTranslationController()
        controller.config.deepseek_api_key = args.api_key or ""
        controller.config.source_language = args.source
        controller.config.target_language = args.target

        if not controller.config.deepseek_api_key:
            print("Error: DeepSeek API key is required.")
            print("Usage: video-translator <video-file> --api-key <your-api-key>")
            return 1

        try:
            print(f"Processing video: {args.video}")
            subtitles_path, video_output_path = controller.process_video(args.video, args.output)

            print("\nProcessing completed.")
            if subtitles_path:
                print(f"Subtitles: {subtitles_path}")
            if video_output_path:
                print(f"Output video: {video_output_path}")
            return 0
        except Exception as exc:
            print(f"Processing failed: {exc}")
            return 1

    if args.video:
        print(f"Video file specified: {args.video}")
        print("It will be opened in GUI mode.")

    main()
    return 0


if __name__ == "__main__":
    sys.exit(cli_main())
