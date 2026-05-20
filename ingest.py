import os
import re
import requests
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
import joblib

# Configuration
LOG_URL = "https://raw.githubusercontent.com/logpai/loghub/master/HDFS/HDFS_2k.log"
LOG_FILE_PATH = "HDFS_2k.log"
PARSED_CSV_PATH = "parsed_logs.csv"
VECTORIZER_PATH = "tfidf_vectorizer.pkl"
FEATURES_PATH = "tfidf_features.pkl"

def download_log_file(url, local_path):
    print(f"Downloading logs from {url}...")
    response = requests.get(url)
    response.raise_for_status()
    with open(local_path, "w", encoding="utf-8") as f:
        f.write(response.text)
    print(f"Downloaded log file to {local_path}")

def clean_message(msg):
    # Mask Block IDs (e.g. blk_38865049064139660 or blk_-6952295868487656571)
    msg = re.sub(r'blk_-?\d+', '<BLOCK_ID>', msg)
    # Mask IP and ports (e.g. 10.251.73.220:50010 or /10.251.42.84)
    msg = re.sub(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}(:\d+)?', '<IP_PORT>', msg)
    # Mask general standalone numbers
    msg = re.sub(r'\b\d+\b', '<NUM>', msg)
    # Standardize whitespace
    msg = re.sub(r'\s+', ' ', msg).strip()
    return msg

def parse_log_line(line):
    # Pattern to match HDFS log format:
    # 081109 203615 148 INFO dfs.DataNode$PacketResponder: PacketResponder 1 for block blk_38865049064139660 terminating
    pattern = r'^(\d{6})\s+(\d{6})\s+(\d+)\s+(INFO|WARN|ERROR|FATAL|DEBUG)\s+([^:]+):\s+(.*)$'
    match = re.match(pattern, line.strip())
    if match:
        date, time_str, thread_id, level, component, message = match.groups()
        # Parse timestamp to a standard ISO-like format: YYYY-MM-DD HH:MM:SS
        timestamp = f"20{date[0:2]}-{date[2:4]}-{date[4:6]} {time_str[0:2]}:{time_str[2:4]}:{time_str[4:6]}"
        cleaned_msg = clean_message(message)
        return {
            "timestamp": timestamp,
            "thread_id": thread_id,
            "level": level,
            "component": component,
            "raw_message": message,
            "cleaned_message": cleaned_msg
        }
    return None

def main():
    # 1. Download logs
    if not os.path.exists(LOG_FILE_PATH):
        download_log_file(LOG_URL, LOG_FILE_PATH)
    
    # 2. Parse logs
    print("Parsing log lines...")
    parsed_records = []
    skipped_count = 0
    
    with open(LOG_FILE_PATH, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                record = parse_log_line(line)
                if record:
                    parsed_records.append(record)
                else:
                    skipped_count += 1
    
    print(f"Skipped {skipped_count} non-matching lines.")
    df = pd.DataFrame(parsed_records)
    print(f"Successfully parsed {len(df)} logs.")
    
    # Save parsed log metadata
    df.to_csv(PARSED_CSV_PATH, index=False)
    print(f"Saved parsed logs metadata to {PARSED_CSV_PATH}")
    
    # 3. Vectorize text messages
    print("Vectorizing cleaned messages with TF-IDF...")
    vectorizer = TfidfVectorizer(max_features=1000)
    tfidf_matrix = vectorizer.fit_transform(df["cleaned_message"])
    
    print(f"TF-IDF Feature Matrix Shape: {tfidf_matrix.shape}")
    
    # Save vectorizer and feature matrix for training phase
    joblib.dump(vectorizer, VECTORIZER_PATH)
    joblib.dump(tfidf_matrix, FEATURES_PATH)
    print("Saved fitted TF-IDF Vectorizer and feature matrix.")

if __name__ == "__main__":
    main()
