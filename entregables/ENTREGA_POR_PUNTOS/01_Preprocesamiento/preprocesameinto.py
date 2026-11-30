"""Alias con el nombre literal que pide la consigna ("preprocesameinto.py")."""
import argparse

from preprocesamiento import RAIZ, __doc__ as _doc, main

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=_doc)
    ap.add_argument("--entrada", default=str(RAIZ / "data/raw/Dataset.csv"))
    ap.add_argument("--seed", type=int, default=67)
    main(ap.parse_args())
