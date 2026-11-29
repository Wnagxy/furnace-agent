import argparse

from ..settings import Settings
from ..integrations.storage import Store


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Remove expired terminal task records only")
    parser.add_argument("--days", type=int, default=30)
    args = parser.parse_args()
    if args.days < 1:
        parser.error("days must be positive")
    print("Expired terminal tasks removed:", Store(Settings.from_env().data_dir).cleanup(args.days))

