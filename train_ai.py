# train_ai.py - trains and compares two AI models for each sign language
import joblib
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from bisa_core import LANGUAGES, read_csv, add_copies

for language in LANGUAGES:
    X, y = read_csv(f"train_{language}.csv")
    print(f"\n{language.upper()}: {len(y)} examples, {len(set(y))} letters")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y)
    X_train, y_train = add_copies(X_train, y_train)  # only the training part

    knn = KNeighborsClassifier(n_neighbors=5).fit(X_train, y_train)
    rf = RandomForestClassifier(n_estimators=100, random_state=42).fit(X_train, y_train)
    print("KNN accuracy:", round(accuracy_score(y_test, knn.predict(X_test)) * 100, 1), "%")
    print("RF accuracy :", round(accuracy_score(y_test, rf.predict(X_test)) * 100, 1), "%")

    X_all, y_all = add_copies(X, y)  # train again with all the data
    knn.fit(X_all, y_all)
    joblib.dump(knn, f"model_{language}.joblib")
    print(f"Model saved: model_{language}.joblib")
