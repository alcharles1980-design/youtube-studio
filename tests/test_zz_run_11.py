import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import zz_grid
def main():
    zz_grid.main(11, 12)
main()
