"""Prepara el único entorno de presentación: .venv con Python 3.14."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import venv

ROOT=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--solo-kernel',action='store_true')
    args=parser.parse_args()
    if sys.version_info[:2]!=(3,14) or sys.maxsize<=2**32:
        raise SystemExit('Use Python 3.14 de 64 bits: py -3.14 instalar.py')
    env=ROOT/'.venv'
    if not (env/'pyvenv.cfg').exists():venv.EnvBuilder(with_pip=True).create(env)
    python=env/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    if not args.solo_kernel:
        subprocess.run([str(python),'-m','pip','install','-r',str(ROOT/'requirements.txt')],check=True)
        subprocess.run([str(python),'-m','pip','check'],check=True)
    subprocess.run([str(python),'-m','ipykernel','install','--prefix',str(env),'--name','infb6052-314','--display-name','.venv (Python 3.14)'],check=True)
    print('Listo. Abra 00_COMENZAR.ipynb en VS Code y seleccione .venv (Python 3.14).')


if __name__=='__main__':main()
