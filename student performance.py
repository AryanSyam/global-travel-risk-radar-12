import pandas as pd
import numpy as np
# Load dataset (semicolon separator)
df = pd.read_csv("student-mat.csv", sep=";")
print("Dataset Shape:", df.shape) # (395, 27)
# Check missing values
print("Missing values:", df.isnull().sum().sum()) # 0

# Outlier handling - cap absences at 95th percentile
abs_q95 = df['absences'].quantile(0.95)
df['absences'] = np.where(df['absences'] > abs_q95, abs_q95, df['absences'])
print("Absences capped at:", abs_q95)
# One-hot encode categorical features
cat_cols = df.select_dtypes(include='object').columns.tolist()
print("Categorical columns:", cat_cols)
df_encoded = pd.get_dummies(df, columns=cat_cols, drop_first=True)
print("Shape after encoding:", df_encoded.shape)
# Define features and target
X = df_encoded.drop(columns=['G3'])
y = df_encoded['G3']
print("Features:", X.shape, "Target:", y.shape)