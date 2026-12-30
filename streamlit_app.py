"""Streamlit Community Cloud entry point.

Streamlit Cloud runs this root file, which keeps the repository root on
``sys.path`` so the ``src`` package imports correctly. The full application
lives in :mod:`src.dashboard`.
"""

from src.dashboard import main

if __name__ == "__main__":
    main()
