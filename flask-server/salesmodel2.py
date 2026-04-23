import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from pathlib import Path

# ///////////////prepare traing data////////////////////

BASE_DIR = Path(__file__).resolve().parent
df = pd.read_csv(BASE_DIR / "Adidas.csv")


# df.drop("Invoice Date", inplace=True, axis=1)
df.drop("Retailer ID", inplace=True, axis=1)

X = df.drop(columns=['Total Sales'])
y = df['Total Sales']
SEED = 42

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=SEED)

# ////////////////////////traing data////////////////////////

cat_feats = X_train.select_dtypes(include=['object'])

# one hot encoding
ohe = OneHotEncoder(handle_unknown='ignore')
ohe.fit(cat_feats)

ohe_feature_names = ohe.get_feature_names_out(input_features=cat_feats.columns)

num_feats_train = X_train.select_dtypes(
    exclude=['object']).reset_index(drop=True)

cat_feats_train = X_train.select_dtypes(include=['object'])
NUM_COLUMNS = num_feats_train.columns.tolist()
CAT_COLUMNS = cat_feats_train.columns.tolist()
X_train_cat_ohe = pd.DataFrame(ohe.transform(
    cat_feats_train).toarray(), columns=ohe_feature_names)
X_train_final = pd.concat([num_feats_train, X_train_cat_ohe], axis=1)
final_columns = X_train_final.columns.values
FINAL_COLUMNS = list(final_columns)

# ///////////////////////testing Data////////////////////////

num_feats_test = X_test.select_dtypes(
    exclude=['object']).reset_index(drop=True)
cat_feats_test = X_test.select_dtypes(include=['object'])
X_test_cat_ohe = pd.DataFrame(ohe.transform(
    cat_feats_test).toarray(), columns=ohe_feature_names)
X_test_final = pd.concat([num_feats_test, X_test_cat_ohe], axis=1)


def finalize_dataline(data_frame):
    # Align incoming data to the same column order used during training.
    num_feats_dataline = (
        data_frame.reindex(columns=NUM_COLUMNS, fill_value=0.0)
        .apply(pd.to_numeric, errors="coerce")
        .fillna(0.0)
        .reset_index(drop=True)
    )
    cat_feats_dataline = (
        data_frame.reindex(columns=CAT_COLUMNS, fill_value="")
        .astype(str)
        .reset_index(drop=True)
    )
    dataline_cat_ohe = pd.DataFrame(ohe.transform(
        cat_feats_dataline).toarray(), columns=ohe_feature_names)
    dataline_final = pd.concat([num_feats_dataline, dataline_cat_ohe], axis=1)
    # Ensure the exact same feature order as training so the saved model works.
    return dataline_final.reindex(columns=FINAL_COLUMNS, fill_value=0.0)
