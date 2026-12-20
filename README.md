# Seasons and imagery in Song ci

Python scripts, data and results for a corpus study of seasons, imagery and sadness in Song ci.

- `data/`: Song ci JSON files from [chinese-poetry](https://github.com/chinese-poetry/chinese-poetry) (folder 宋词, commit d651e49, downloaded 12 December 2026; MIT licence, see `data/LICENSE_chinese-poetry`)
- `01_load_stats.py` to `05_full_tables.py`: the analysis steps, run in order by `run_all.py`
- `out/`: results (tables, figures)
- `song_ci_report.pdf`: the report

To run: install the packages in `requirements.txt` and run `python run_all.py`.
