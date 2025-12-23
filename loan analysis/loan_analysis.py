import pandas as pd
import sqlite3
import matplotlib.pyplot as plt

############################################
# 1. 데이터 로드 및 SQLite 적재
############################################

# CSV 파일 로드
df = pd.read_csv("loan data/loan_data_final.csv")

# SQLite DB 연결
conn = sqlite3.connect("loan.db")

# 테이블 생성
df.to_sql("loan", conn, if_exists="replace", index=False)

print("loan 테이블 생성 완료\n")

############################################
# 2. 고객 데이터 탐색 (기본 통계)
############################################

query_basic_stats = """
SELECT
    COUNT(*) AS total_customers,
    AVG(credit_score) AS avg_credit_score,
    AVG(monthly_income) AS avg_monthly_income,
    AVG(debt_ratio) AS avg_debt_ratio,
    AVG(loan_amount) AS avg_loan_amount
FROM loan;
"""

basic_stats = pd.read_sql(query_basic_stats, conn)
print("전체 고객 기본 통계")
print(basic_stats, "\n")

############################################
# 3. 상환 여부(repaid) 기준 그룹 분석
############################################

query_repaid_group = """
SELECT
    repaid,
    COUNT(*) AS customers,
    AVG(credit_score) AS avg_credit_score,
    AVG(monthly_income) AS avg_monthly_income,
    AVG(debt_ratio) AS avg_debt_ratio
FROM loan
GROUP BY repaid;
"""

repaid_group = pd.read_sql(query_repaid_group, conn)
print("상환 여부 기준 그룹 분석")
print(repaid_group, "\n")

############################################
# 4. 시각화 1
# monthly_income vs debt_ratio (repaid 기준)
############################################

query_viz1 = """
SELECT monthly_income, debt_ratio, repaid
FROM loan;
"""

viz_df1 = pd.read_sql(query_viz1, conn)

plt.figure(figsize=(8, 6))
for r in [0, 1]:
    subset = viz_df1[viz_df1["repaid"] == r]
    plt.scatter(
        subset["monthly_income"],
        subset["debt_ratio"],
        label=f"repaid={r}",
        alpha=0.6
    )

plt.xlabel("Monthly Income")
plt.ylabel("Debt Ratio")
plt.title("Monthly Income vs Debt Ratio by Repayment Status")
plt.legend()
plt.show()

############################################
# 5. 시각화 2
# credit_score vs loan_amount (repaid 기준)
############################################

query_viz2 = """
SELECT credit_score, loan_amount, repaid
FROM loan;
"""

viz_df2 = pd.read_sql(query_viz2, conn)

plt.figure(figsize=(8, 6))
for r in [0, 1]:
    subset = viz_df2[viz_df2["repaid"] == r]
    plt.scatter(
        subset["credit_score"],
        subset["loan_amount"],
        label=f"repaid={r}",
        alpha=0.6
    )

plt.xlabel("Credit Score")
plt.ylabel("Loan Amount")
plt.title("Credit Score vs Loan Amount by Repayment Status")
plt.legend()
plt.show()

############################################
# 6. SQL 기반 유저 세그먼트 정의
############################################

query_segmentation = """
SELECT *,
CASE
    WHEN credit_score >= 700 AND debt_ratio < 0.3 THEN 'LOW_RISK'
    WHEN credit_score BETWEEN 600 AND 699 THEN 'MID_RISK'
    ELSE 'HIGH_RISK'
END AS risk_group
FROM loan;
"""

segment_df = pd.read_sql(query_segmentation, conn)
print("유저 세그먼트 예시")
print(segment_df.head(), "\n")

############################################
# 7. 위험군별 상환 성공률 분석
############################################

query_segment_result = """
SELECT
    risk_group,
    COUNT(*) AS customers,
    ROUND(AVG(repaid), 3) AS repayment_rate
FROM (
    SELECT *,
    CASE
        WHEN credit_score >= 700 AND debt_ratio < 0.3 THEN 'LOW_RISK'
        WHEN credit_score BETWEEN 600 AND 699 THEN 'MID_RISK'
        ELSE 'HIGH_RISK'
    END AS risk_group
    FROM loan
)
GROUP BY risk_group;
"""

segment_result = pd.read_sql(query_segment_result, conn)
print("위험군별 상환 성공률")
print(segment_result)

############################################
# 8. DB 연결 종료
############################################

conn.close()
