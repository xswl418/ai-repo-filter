import requests
import pandas as pd
import time

from pathlib import Path

def search_repositories(url, search_conditions):
    for attempt in range(1,4):
        try:
            response = requests.get(
                url,
                params=search_conditions,
                timeout = 10
            )
            if response.status_code == 200:
                data = response.json()
                return data["items"]

            else:
                print("搜索失败，状态码：", response.status_code)
                return []

        except requests.RequestException as error:
            print("第", attempt, "次网络请求失败:", error)

            if attempt <3:
                print("等待2秒后重试")
                time.sleep(2)

    print("连续3次请求失败，请稍后再试")
    return []

def build_repo_info(repository):
    repo_info = {
        "name": repository["full_name"],
        "description": repository["description"],
        "stars": repository["stargazers_count"],
        "url": repository["html_url"],
    }
    return repo_info

def get_minimum_stars():
    while True:
        minimum_stars_text = input("请输入最低Star: ")

        try:
            minimum_stars = int(minimum_stars_text)

            if minimum_stars >= 0:
                return minimum_stars

            else:
                print("最低Star不能是负数")

        except ValueError:
            print("请输入0或正整数")

keyword = input("请输入搜索关键词：")
minimum_stars = get_minimum_stars()

url = "https://api.github.com/search/repositories"

query = keyword + " in:name,description"

search_conditions = {
    "q": query,
    "sort": "stars",
    "order": "desc",
    "per_page": 10
}

repositories = search_repositories(url, search_conditions)
search_results = []
for repository in repositories:
    repo_info = build_repo_info(repository)
    search_results.append(repo_info)

if len(search_results) ==0:
    print("没有找到候选仓库")

else:
    table = pd.DataFrame(search_results)

    filtered_table = table[table["stars"] >= minimum_stars]
    if len(filtered_table) == 0:
        print("找到候选仓库，但没有仓库达到最低Star")

    else:
        sorted_table = filtered_table.sort_values(
            by="stars",
            ascending=False
        )

        print(sorted_table[["name", "stars"]])
        print("符合条件的仓库数量：", len(sorted_table))

        project_dir = Path(__file__).parent
        csv_path = project_dir / "filtered_repositories.csv"

        sorted_table.to_csv(
            csv_path,
            index=False,
            encoding="utf-8-sig"
        )

        print("筛选结果已保存")