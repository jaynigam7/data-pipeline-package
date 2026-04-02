"""
Data Pipeline Main Entry Point

This module provides the main entry point for running the data pipeline.
Supports:
- Config-based execution
- Auto-detection and execution with just a dataset
- Scheduled execution
"""

import sys
import argparse
import yaml
import json
from pathlib import Path
from typing import Optional, Dict, Any

# Add parent directory to path to allow imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from data_pipeline.cli import build_pipeline_from_config, schedule_pipeline
from data_pipeline.utils.logger import get_logger


logger = get_logger("DataPipeline")


def validate_config_path(config_path: str) -> Path:
    """
    Validate that the config file exists.
    
    Args:
        config_path: Path to the config file
        
    Returns:
        Path object if valid
        
    Raises:
        FileNotFoundError: If config file doesn't exist
    """
    config = Path(config_path)
    if not config.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    if not config.is_file():
        raise ValueError(f"Config path is not a file: {config_path}")
    return config


def validate_data_file(data_path: str) -> Path:
    """
    Validate that the data file exists and is supported.
    
    Args:
        data_path: Path to the data file
        
    Returns:
        Path object if valid
        
    Raises:
        FileNotFoundError: If data file doesn't exist
        ValueError: If file format is not supported
    """
    data = Path(data_path)
    if not data.exists():
        raise FileNotFoundError(f"Data file not found: {data_path}")
    if not data.is_file():
        raise ValueError(f"Data path is not a file: {data_path}")
    
    supported = {".csv", ".json", ".xlsx", ".xls", ".parquet"}
    if data.suffix.lower() not in supported:
        raise ValueError(f"Unsupported file format: {data.suffix}. Supported: {supported}")
    
    return data


def detect_ingestion_type(data_path: str) -> str:
    """
    Auto-detect ingestion type based on file extension.
    
    Args:
        data_path: Path to the data file
        
    Returns:
        Ingestion type (csv, json, api, database)
    """
    suffix = Path(data_path).suffix.lower()
    
    type_map = {
        ".csv": "csv",
        ".json": "json",
        ".xlsx": "csv",  # Read Excel as CSV-like
        ".xls": "csv",
        ".parquet": "csv",
    }
    
    return type_map.get(suffix, "csv")


def generate_auto_config(data_path: str) -> Dict[str, Any]:
    """
    Generate a default configuration for the given data file.
    
    Args:
        data_path: Path to the data file
        
    Returns:
        Configuration dictionary
    """
    data_file = validate_data_file(data_path)
    ingestion_type = detect_ingestion_type(data_path)
    
    # Output paths
    output_dir = data_file.parent / "processed"
    output_dir.mkdir(exist_ok=True)
    output_name = data_file.stem
    
    config = {
        "ingestion": {
            "type": ingestion_type,
            "path": str(data_file.absolute()),
            "read_options": {
                "sep": ",",
                "encoding": "utf-8"
            }
        },
        "cleaning": {
            "rules": {
                "drop_nulls": False,
                "drop_duplicates": True,
            }
        },
        "transformation": {
            "transform": {
                "filter": None,
                "aggregations": None,
                "feature_engineering": None
            }
        },
        "validation": {
            "rules": {
                "row_count_min": 1,
            }
        },
        "loading": {
            "output": {
                "csv": str(output_dir / f"{output_name}_processed.csv"),
                "parquet": str(output_dir / f"{output_name}_processed.parquet"),
            }
        }
    }
    
    logger.info(f"Generated auto-config for: {data_file.name}")
    return config


def save_temp_config(config: Dict[str, Any], config_path: Optional[str] = None) -> str:
    """
    Save configuration to a temporary file.
    
    Args:
        config: Configuration dictionary
        config_path: Optional path to save config (defaults to temp dir)
        
    Returns:
        Path to saved config file
    """
    if not config_path:
        config_dir = Path(__file__).parent / "config"
        config_dir.mkdir(exist_ok=True)
        config_path = str(config_dir / "_auto_config.yaml")
    
    with open(config_path, "w") as f:
        yaml.dump(config, f, default_flow_style=False)
    
    logger.info(f"Saved auto-config to: {config_path}")
    return config_path


def run_auto_pipeline(data_path: str, schedule_interval: int = 0) -> int:
    """
    Run pipeline with auto-detected configuration.
    
    Args:
        data_path: Path to the data file
        schedule_interval: Optional interval in seconds for scheduled execution (0 = run once)
        
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        logger.info(f"\n{'='*60}")
        logger.info(f"AUTO-PIPELINE MODE - Dataset: {data_path}")
        logger.info(f"{'='*60}\n")
        
        # Generate config automatically
        config = generate_auto_config(data_path)
        
        # Save config temporarily
        config_path = save_temp_config(config)
        
        # Run pipeline
        logger.info("Building pipeline from auto-generated configuration...")
        from data_pipeline.cli import build_pipeline_from_config
        orchestrator = build_pipeline_from_config(config_path)
        
        if schedule_interval > 0:
            logger.info(f"Starting scheduled pipeline execution (interval: {schedule_interval}s)")
            schedule_pipeline(orchestrator, schedule_interval)
        else:
            logger.info("Executing pipeline...")
            orchestrator.run()
            logger.info("\n[SUCCESS] Pipeline execution completed successfully!")
            logger.info(f"Output saved to processed/ directory\n")
        
        return 0
        
    except FileNotFoundError as e:
        logger.error(f"File error: {e}")
        return 1
    except ValueError as e:
        logger.error(f"Invalid input: {e}")
        return 1
    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}", exc_info=True)
        return 1


def run_pipeline(config_path: str, schedule_interval: int = 0) -> int:
    """
    Execute the data pipeline with the given config.
    
    Args:
        config_path: Path to the configuration file
        schedule_interval: Optional interval in seconds for scheduled execution (0 = run once)
        
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        logger.info(f"Loading config from: {config_path}")
        config_path = str(validate_config_path(config_path))
        
        logger.info("Building pipeline from configuration...")
        orchestrator = build_pipeline_from_config(config_path)
        
        if schedule_interval > 0:
            logger.info(f"Starting scheduled pipeline execution (interval: {schedule_interval}s)")
            schedule_pipeline(orchestrator, schedule_interval)
        else:
            logger.info("Executing pipeline...")
            orchestrator.run()
            logger.info("[SUCCESS] Pipeline execution completed successfully")
            
        return 0
        
    except FileNotFoundError as e:
        logger.error(f"Configuration error: {e}")
        return 1
    except ValueError as e:
        logger.error(f"Invalid configuration: {e}")
        return 1
    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}", exc_info=True)
        return 1


def get_default_config_path() -> Optional[str]:
    """
    Get the default config file path if it exists.
    
    Returns:
        Path to sample_config.yaml if it exists, None otherwise
    """
    default_config = Path(__file__).parent / "config" / "sample_config.yaml"
    return str(default_config) if default_config.exists() else None


def main(args: Optional[list] = None) -> int:
    """
    Main entry point with argument parsing.
    Simplified to accept file path as positional argument.
    
    Args:
        args: Command line arguments (for testing, defaults to sys.argv[1:])
        
    Returns:
        Exit code
    """
    parser = argparse.ArgumentParser(
        description="Data Pipeline - Automated ETL Framework",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
SIMPLEST USAGE:
   Just provide the file path and everything is automated!
   
   python main.py data.csv
   python main.py sales.json
   python main.py /path/to/customers.xlsx

ADVANCED OPTIONS:
   python main.py data.csv --schedule 3600          # Auto-process every hour
   python main.py --config config/custom.yaml       # Use custom config
   python main.py data.csv --verbose               # Show detailed logs

SUPPORTED FORMATS:
   CSV, JSON, Excel (.xlsx, .xls), Parquet

WHAT HAPPENS AUTOMATICALLY:
   ✓ Detects file format
   ✓ Creates optimal configuration
   ✓ Cleans data (removes duplicates)
   ✓ Validates quality
   ✓ Saves processed output
        """
    )
    
    default_config = get_default_config_path()
    
    # POSITIONAL ARGUMENT: File path (simplest mode)
    parser.add_argument(
        "data_file",
        nargs="?",
        type=str,
        default=None,
        metavar="FILE",
        help="Path to input data file (CSV/JSON/Excel) - AUTO mode"
    )
    
    parser.add_argument(
        "--config",
        type=str,
        default=default_config,
        metavar="FILE",
        help=f"Path to config YAML/JSON file (overrides auto-mode)"
    )
    
    parser.add_argument(
        "--schedule",
        type=int,
        default=0,
        metavar="SECONDS",
        help="Schedule interval in seconds (0 = run once, default: 0)"
    )
    
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    
    parsed_args = parser.parse_args(args)
    
    # PRIORITY 1: Positional argument (file path) - SIMPLEST MODE
    if parsed_args.data_file:
        return run_auto_pipeline(parsed_args.data_file, parsed_args.schedule)
    
    # PRIORITY 2: Custom config file
    if parsed_args.config and parsed_args.config != default_config:
        return run_pipeline(parsed_args.config, parsed_args.schedule)
    
    # PRIORITY 3: Default config
    if default_config:
        return run_pipeline(default_config, parsed_args.schedule)
    
    # No args provided
    parser.print_help()
    print("\n[ERROR] Please provide a data file path or config file")
    return 1


if __name__ == "__main__":
    sys.exit(main())

