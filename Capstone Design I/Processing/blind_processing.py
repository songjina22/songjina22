import pandas as pd
import re
from konlpy.tag import Okt

# CSV 파일을 데이터프레임으로 불러오기
df = pd.read_csv('blind_review.csv', encoding='utf-8')

# 정규표현식을 사용하여 특수문자 제거
def clean_text(text):
    # 정규표현식을 사용하여 특수문자 제거
    cleaned_text = re.sub(r'[^\w\s]', '', str(text))
    return cleaned_text

# 열 목록
columns_to_clean = ['네이버 장점', '네이버 단점', '카카오 장점', '카카오 단점',
                    '라인 장점', '라인 단점']

# 각 열에 대해 특수문자 정제 적용
for column in columns_to_clean:
    df[column] = df[column].apply(clean_text)


# Okt 객체 생성
okt = Okt()

# 각 장점 열에 대해 불용어 제거 수행
for column in columns_to_clean:
    df[column] = df[column].apply(lambda x: ' '.join([word for word in okt.morphs(x) if word not in stop_words]))

# 결과 출력
for column in columns_to_clean:
    print(f"{column} 불용어 제거 후: {df[column]}")

# CSV 파일로 저장 (불용어 처리된 데이터프레임)
df.to_csv('blind_review_cleaned.csv', index=False, encoding='utf-8')


