# Zippto Night Owl: are late-night orders making or losing money?

**Answer:** losing. Night orders lose Rs 21.52 each; day orders earn Rs 97.17.

- [Report with CFO memo](report.pdf)
- Live dashboard: https://zippto-night-owl-analysis-siddhi-kengar.streamlit.app
- [Analysis notebook](zippto_night_owl.ipynb)
- [12 answers with code](answer_table.md)

## Run
```
pip install -r requirements.txt notebook
python -m notebook zippto_night_owl.ipynb
python -m streamlit run app.py
```
The notebook looks for the dataset zip in this folder or in Downloads.
`orders_clean.csv.gz` is the cleaned data the dashboard reads; the notebook creates it.

Margin does not deduct refunds; the report shows the effect of deducting them.
