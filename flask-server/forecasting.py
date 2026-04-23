import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from pathlib import Path


def futureForecast(
    csv_path: str | Path | None = None,
    model_path: str | Path | None = None,
):
    # Lazy-import TF/Keras so the Flask server can start even if TensorFlow
    # isn't installed (or is broken) in the current environment. If TF isn't
    # available, we fall back to a simple baseline forecast so the UI still works.
    try:
        from tensorflow.keras.models import load_model  # type: ignore
    except Exception:  # pragma: no cover
        load_model = None  # type: ignore[assignment]

    base_dir = Path(__file__).resolve().parent
    model_file = Path(model_path) if model_path is not None else (base_dir / "LSTM_model4.keras")
    csv_file = Path(csv_path) if csv_path is not None else (base_dir / "Adidas_Sales.csv")
    df = pd.read_csv(csv_file)
    X = df[["Invoice Date", "Total Sales"]].copy()

    # Data preprocessing
    X.loc[:, "Invoice Date"] = pd.to_datetime(X["Invoice Date"])
    X = X.sort_values(by="Invoice Date")
    X.rename(columns={"Invoice Date": "ds", "Total Sales": "y"}, inplace=True)
    X = X.groupby("ds").sum()
    X.reset_index(inplace=True)

    # Handling missing values
    X = (
        X.set_index("ds")
        .reindex(pd.date_range("01/01/2020", "31/12/2021", freq="D"))
        .reset_index()
    )
    X.rename(columns={"index": "ds"}, inplace=True)

    count = 0
    for i in range(10):
        if X["y"].isnull().sum():
            count = count+1
            X["y"] = X["y"].fillna(X["y"].rolling(window=5, min_periods=1).mean())
        else:
            print("ran ", count, " times")
            break

    X.set_index("ds", inplace=True)
    X.index.freq = "D"

    # Train-test split
    train = X.iloc[:670]
    test = X.iloc[670:].copy()

    # Fallback path when TensorFlow isn't available in the environment.
    if load_model is None:  # pragma: no cover
        last_value = float(train["y"].iloc[-1])
        test.loc[:, "Predictions"] = [last_value] * len(test)
        test.drop(columns=["y"], inplace=True)
        return test.to_json()

    model = load_model(model_file)
    n_input = 14
    n_features = 1

    # Scaling data
    scaler = MinMaxScaler()
    scaler.fit(train)
    scaled_train = scaler.transform(train)
    test_predictions: list[np.ndarray] = []

    first_eval_batch = scaled_train[-n_input:]
    current_batch = first_eval_batch.reshape((1, n_input, n_features))
    for _ in range(len(test)):
        current_pred = model.predict(current_batch, verbose=0)[0]
        test_predictions.append(current_pred)
        current_batch = np.append(current_batch[:, 1:, :], [[current_pred]], axis=1)

    # Inverse scaling
    true_predictions = scaler.inverse_transform(test_predictions)
    test.loc[:, "Predictions"] = true_predictions
    test.drop(columns=["y"], inplace=True)
    return test.to_json()
