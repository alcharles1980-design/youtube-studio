import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import zz_mutlib
def main():
    zz_mutlib.main(10, 14)
main()
