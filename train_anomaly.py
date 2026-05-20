import pandas as pd
import joblib
from sklearn.ensemble import IsolationForest

# Configuration
PARSED_CSV_PATH = "parsed_logs.csv"
FEATURES_PATH = "tfidf_features.pkl"
VECTORIZER_PATH = "tfidf_vectorizer.pkl"
MODEL_PATH = "anomaly_detector.pkl"

def main():
    # 1. Load data and features
    print("Loading parsed logs and TF-IDF feature matrix...")
    df = pd.read_csv(PARSED_CSV_PATH)
    tfidf_matrix = joblib.load(FEATURES_PATH)
    vectorizer = joblib.load(VECTORIZER_PATH)
    
    # 2. Configure and fit Isolation Forest model
    print("Training Isolation Forest model (contamination=0.05, random_state=42)...")
    clf = IsolationForest(contamination=0.05, random_state=42)
    predictions = clf.fit_predict(tfidf_matrix)
    scores = clf.decision_function(tfidf_matrix)  # lower anomaly score means more anomalous
    
    # Add predictions and scores to the dataframe
    df["prediction"] = predictions
    df["anomaly_score"] = scores
    
    # 3. Analyze results
    anomalies = df[df["prediction"] == -1]
    normal = df[df["prediction"] == 1]
    
    print(f"Total log entries: {len(df)}")
    print(f"Normal logs (1): {len(normal)}")
    print(f"Anomalous logs (-1): {len(anomalies)}")
    
    # Print sample normal logs
    print("\n--- Sample Normal Logs (Top 3) ---")
    for idx, row in normal.head(3).iterrows():
        print(f"[{row['level']}] {row['raw_message']} (Score: {row['anomaly_score']:.4f})")
        
    # Print sample anomalous logs
    print("\n--- Sample Anomalous Logs (Top 3) ---")
    for idx, row in anomalies.head(3).iterrows():
        print(f"[{row['level']}] {row['raw_message']} (Score: {row['anomaly_score']:.4f})")
        
    # Save the dataframe with predictions
    df.to_csv("scored_logs.csv", index=False)
    print("Saved scored logs to scored_logs.csv")
    
    # 4. Serialize artifacts
    print(f"Saving model to {MODEL_PATH}...")
    joblib.dump(clf, MODEL_PATH)
    
    print(f"Saving vectorizer to {VECTORIZER_PATH}...")
    joblib.dump(vectorizer, VECTORIZER_PATH)
    
    print("Serialization complete.")

if __name__ == "__main__":
    main()
