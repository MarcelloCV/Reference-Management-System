from data import *
from lib.search import *

from . import cli
from .bootstrap import bootstrap


def main():
    bootstrap()
    init_db()
    cli.app()

if __name__ == "__main__":
    main()
