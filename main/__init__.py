# from database import *

# from lib.search import *

# from .bootstrap import bootstrap

from . import cli

def main():
    # bootstrap()
    # init_db()
    cli.app()

if __name__ == "__main__":
    main()
