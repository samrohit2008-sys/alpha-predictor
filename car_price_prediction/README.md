# Alpha Predictor – Used Car Price Prediction

## Run it
```
pip install -r requirements.txt
python train.py      # trains the model (already done once; re-run any time)
python app.py        # starts the website
```
Open http://127.0.0.1:5000 in your browser.

## Folder
- data/car_data.csv   – training data
- train.py            – trains and saves the model
- model/              – saved model + metadata
- app.py              – Flask server
- templates/, static/ – website pages, CSS, JS
