import argparse
from src.config import load_config

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", default="config.yaml")
    args = p.parse_args()
    cfg = load_config(args.config)
    print("Loaded config data_root:", cfg.get("data_root"))

if __name__ == "__main__":
    main()
