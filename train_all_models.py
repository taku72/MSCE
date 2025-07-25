import pandas as pd
import joblib
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeRegressor
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report

# Load data
DATA_PATH = 'cleaned_student_scores.xlsx'
df = pd.read_excel(DATA_PATH)

# Use only score_1 to score_5 as features, drop others
features = ['score_1', 'score_2', 'score_3', 'score_4', 'score_5']
X = df[features]
y = df['final_score']

# Split for validation
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

os.makedirs('models', exist_ok=True)

# StandardScaler for SVM, KNN, LogReg
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)
joblib.dump(scaler, 'models/standard_scaler.pkl')

# 1. Random Forest Classifier
rf = RandomForestClassifier(n_estimators=100, random_state=42)
rf.fit(X_train, y_train)
joblib.dump(rf, 'models/random_forest_classifier_model(1).pkl')
print('Random Forest accuracy:', accuracy_score(y_test, rf.predict(X_test)))

# 2. Decision Tree Regressor
# (regression, but used for classification-like output)
dt = DecisionTreeRegressor(random_state=42)
dt.fit(X_train, y_train)
joblib.dump(dt, 'models/decision_tree_regressor_model_tuned.pkl')
print('Decision Tree R2:', dt.score(X_test, y_test))

# 3. SVM (RBF Kernel) - use scaled features
svm = SVC(kernel='rbf', probability=True, random_state=42)
svm.fit(X_train_scaled, y_train)
joblib.dump(svm, 'models/svm_(rbf_kernel)_model(1).pkl')
print('SVM (RBF) accuracy:', accuracy_score(y_test, svm.predict(X_test_scaled)))

# 4. KNN (optional, not used in app yet)
knn = KNeighborsClassifier(n_neighbors=5)
knn.fit(X_train_scaled, y_train)
joblib.dump(knn, 'models/knn_model.pkl')
print('KNN accuracy:', accuracy_score(y_test, knn.predict(X_test_scaled)))

# 5. Logistic Regression (optional, not used in app yet)
logreg = LogisticRegression(multi_class='multinomial', solver='lbfgs', max_iter=1000)
logreg.fit(X_train_scaled, y_train)
joblib.dump(logreg, 'models/logreg_model.pkl')
print('Logistic Regression accuracy:', accuracy_score(y_test, logreg.predict(X_test_scaled)))

# 6. XGBoost (0-indexed target)
y_train_xgb = y_train - y_train.min()
y_test_xgb = y_test - y_test.min()
xgb = XGBClassifier(objective='multi:softmax', num_class=len(y_train.unique()), use_label_encoder=False, eval_metric='mlogloss', random_state=42)
xgb.fit(X_train, y_train_xgb)
joblib.dump(xgb, 'models/xgboost_model.pkl')
y_pred_xgb = xgb.predict(X_test) + y_train.min()
print('XGBoost accuracy:', accuracy_score(y_test, y_pred_xgb)) 