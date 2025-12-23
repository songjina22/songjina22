# =========================
# WordCloud: Clean Version
# =========================
import os
import pandas as pd
import matplotlib.pyplot as plt
from wc_visualize import WordCloud

# 1) 폰트 경로
# - Windows 예시: r"C:\Windows\Fonts\malgun.ttf"
# - macOS 예시: "/System/Library/Fonts/Supplemental/AppleGothic.ttf"
# - Linux/Colab 예시(나눔): "/usr/share/fonts/truetype/nanum/NanumBarunGothic.ttf"
FONT_PATH_CANDIDATES = [
    "/usr/share/fonts/truetype/nanum/NanumBarunGothic.ttf",  # Colab/Linux (Nanum)
    "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
    r"C:\Windows\Fonts\malgun.ttf",                           # Windows (맑은 고딕)
    "/System/Library/Fonts/Supplemental/AppleGothic.ttf",     # macOS
]

def get_font_path(candidates=FONT_PATH_CANDIDATES):
    for path in candidates:
        if os.path.exists(path):
            return path
    raise FileNotFoundError(
        "사용 가능한 한글 폰트를 찾지 못했어요. FONT_PATH_CANDIDATES에 폰트 경로를 추가해 주세요."
    )

FONT_PATH = get_font_path()

# 2) 단일 컬럼 워드클라우드 생성 함수
def generate_wordcloud_for_column(
    df: pd.DataFrame,
    column: str,
    font_path: str = FONT_PATH,
    width: int = 800,
    height: int = 400,
    background_color: str = "white",
    max_words: int = 200,
    save_dir: str | None = None,
):
    # 컬럼 존재 체크
    if column not in df.columns:
        print(f"[SKIP] '{column}' 컬럼이 없습니다.")
        return

    # NaN 제거 + 문자열 변환 + 공백 join
    series = df[column].dropna().astype(str)
    text = " ".join(series.tolist()).strip()

    if not text:
        print(f"[SKIP] '{column}' 컬럼에 텍스트가 비어있습니다.")
        return

    wc = WordCloud(
        font_path=font_path,
        background_color=background_color,
        width=width,
        height=height,
        max_words=max_words,
        collocations=False,  # 단어 뭉침(바이그램) 방지
    ).generate(text)

    plt.figure(figsize=(10, 5))
    plt.imshow(wc, interpolation="bilinear")
    plt.axis("off")
    plt.title(f"Word Cloud - {column}")
    plt.tight_layout()
    plt.show()

    # 저장 옵션
    if save_dir is not None:
        os.makedirs(save_dir, exist_ok=True)
        save_path = os.path.join(save_dir, f"wordcloud_{column}.png")
        wc.to_file(save_path)
        print(f"[SAVED] {save_path}")

# 3) CSV 하나를 받아서 모든 컬럼 워드클라우드 생성
def generate_wordclouds_from_csv(
    csv_path: str,
    save_dir: str | None = None,
    encoding: str | None = None,  # 필요하면 "utf-8-sig" 같은 값 넣기
):
    df = pd.read_csv(csv_path, encoding=encoding) if encoding else pd.read_csv(csv_path)

    print(f"[LOAD] {csv_path} | rows={len(df)}, cols={len(df.columns)}")
    for col in df.columns:
        generate_wordcloud_for_column(df, col, save_dir=save_dir)

# =========================
# 실행부 (기업별)
# =========================
generate_wordclouds_from_csv("wordcloud_visualization/for_wordcloud/kakao_tokenized_data.csv", save_dir="wordcloud_kakao")
generate_wordclouds_from_csv("wordcloud_visualization/for_wordcloud/line_tokenized_data.csv", save_dir="wordcloud_line")
generate_wordclouds_from_csv("wordcloud_visualization/for_wordcloud/naver_tokenized_data_hap.csv", save_dir="wordcloud_naver")
