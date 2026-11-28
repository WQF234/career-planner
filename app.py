"""大学生学业与生涯规划 AI 助手 —— Streamlit 布局示例

运行：streamlit run app.py
说明：本文件重点演示「侧边栏画像 + 主区对话/报告」的布局与状态管理，
      模型调用集中在 call_model()，替换成你自己的 API 即可。
"""

import time

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="大学生学业与生涯规划 AI 助手", page_icon="🎓", layout="wide")

# ---------------------------------------------------------------- 状态与画像

DEFAULT_PROFILE = {
    "grade": "大一",
    "major": "软件工程",
    "goal": "未定",
    "gpa": 3.2,
    "hours": 10,
    "city": "开封",
    "skills": [],
}

WEIGHTS = {"grade": 0.15, "major": 0.15, "goal": 0.25, "gpa": 0.1,
           "hours": 0.1, "city": 0.05, "skills": 0.2}


def init_state() -> None:
    ss = st.session_state
    ss.setdefault("profile", dict(DEFAULT_PROFILE))
    ss.setdefault("messages", [])
    ss.setdefault("report", None)


def completeness(p: dict) -> int:
    """画像完整度：目标为「未定」时只算一半权重。"""
    score = 0.0
    for key, weight in WEIGHTS.items():
        value = p.get(key)
        if key == "goal":
            score += weight * (0.5 if value == "未定" else 1.0)
        elif isinstance(value, list):
            score += weight if value else 0.0
        elif value in (None, "", 0):
            score += 0.0
        else:
            score += weight
    return int(round(score * 100))


def build_prompt(p: dict) -> str:
    """把画像拼成给模型的系统提示词（真实项目里还可以拼入课程表、成绩单）。"""
    return (
        "你是一名大学生学业与生涯规划顾问，回答要具体、可执行、贴合中国高校实际。\n"
        f"学生画像：{p['grade']}／{p['major']}／目标方向：{p['goal']}／"
        f"GPA：{p['gpa']}／每周可投入 {p['hours']} 小时／所在城市：{p['city']}／"
        f"已掌握：{'、'.join(p['skills']) if p['skills'] else '暂无记录'}。\n"
        "输出结构：先给结论，再给 3 条按优先级排序的动作，最后指出一个风险点。"
    )


def call_model(question: str, p: dict) -> str:
    """占位实现：按画像规则返回一条结构化建议。替换为真实模型调用即可。"""
    time.sleep(0.4)
    grade_line = {
        "大一": "先把基础课和一件小作品跑通，别急着追热门框架。",
        "大二": "开始收窄方向，用竞赛或项目验证自己到底喜欢哪一段。",
        "大三": "考研与就业分岔点，先定主路再留备选，避免两头都半途。",
        "大四": "以结果为导向：毕业设计、求职或复试材料要并行推进。",
    }[p["grade"]]

    if p["goal"] == "考研":
        actions = ["确定目标院校与专业课科目，倒排 12 个月复习节奏",
                   "本学期把数学与英语拉到可复用水平，专业课同步过一遍",
                   "联系一位在读学长，校准复试与导师信息"]
    elif p["goal"] == "就业":
        actions = ["用 3 个月做 1 个能演示的项目，写进简历",
                   "补齐 Git、命令行与一门主力语言的项目级用法",
                   "本学期末投一次实习或校内竞赛，拿到第一份反馈"]
    elif p["goal"] == "考公":
        actions = ["确认目标地区与岗位类别，对照专业目录筛选",
                   "行测先做真题定基线，按模块补短板",
                   "把申论素材积累成每周固定动作"]
    else:
        actions = ["用一学期做两次小实验：一次偏学术、一次偏工程",
                   "记录每次投入后的真实感受，形成自己的偏好证据",
                   "学期末做一次复盘，把「未定」收敛成 1 个主方向"]

    return (
        f"**结论**：{grade_line}\n\n"
        f"**接下来 3 个动作**（每周可投入 {p['hours']} 小时）\n"
        f"1. {actions[0]}\n2. {actions[1]}\n3. {actions[2]}\n\n"
        f"**风险点**：目标方向目前是「{p['goal']}」，"
        "如果到学期末还没有明确取舍，规划会一直停留在泛泛建议上。"
    )


def build_report(p: dict) -> str:
    """报告生成：真实项目里把 build_prompt 交给模型，这里用模板演示结构。"""
    goal = p["goal"] if p["goal"] != "未定" else "待定（建议本学期末收敛）"
    return f"""# {p['grade']}·{p['major']} 学业与生涯规划报告

> 生成依据：目标方向「{goal}」、GPA {p['gpa']}、每周可投入 {p['hours']} 小时、意向城市 {p['city']}。

## 一、总体判断
当前最大的问题不是「不够努力」，而是**路线未收敛**。在目标为「{goal}」的前提下，
本学期应当以「基础能力 + 一次真实反馈」为主线，而不是同时铺开多条战线。

## 二、本学期 16 周节奏
| 阶段 | 周次 | 重点 | 可验收产出 |
| --- | --- | --- | --- |
| 启动 | 1-3 | 补齐基础课短板，确定 1 个主方向 | 一份周计划表 |
| 建设 | 4-10 | 项目/复习主线推进，每周固定复盘 | 项目可运行版本 或 一轮真题 |
| 冲刺 | 11-14 | 集中产出：投递、竞赛或模考 | 简历/作品/成绩单 |
| 复盘 | 15-16 | 复盘投入产出，调整下学期方向 | 一页复盘结论 |

## 三、能力清单
- 硬技能：一门主力语言的项目级用法、Git、基本的数据结构
- 软技能：把一件事讲清楚（汇报、简历、面试自我介绍）
- 信息能力：会查院校/岗位要求，会对照差距

## 四、风险与备选
1. 目标方向长期「未定」→ 每学期做一次二选一实验。
2. 投入时间被课程挤压 → 把 {p['hours']} 小时拆成 4 个可执行小块，别指望整块时间。
3. 只学不产出 → 每个阶段都设一个可验收产出，没有产出就等于没学。
"""


# ---------------------------------------------------------------- 甘特图：数据与图表

GRADE_TO_SEMESTER = {"大一": 1, "大二": 3, "大三": 5, "大四": 7}
PHASE_COLORS = ["#3F5C8A", "#2F6B55", "#9A6A2F", "#6A5B7B"]


def semester_tasks(p: dict) -> pd.DataFrame:
    """本学期 16 周节奏：阶段固定，建设/冲刺的内容随目标方向切换。"""
    goal = p["goal"]
    if goal == "考研":
        build_focus, sprint_focus = "数学+专业课复习", "真题模考+院校确认"
    elif goal == "就业":
        build_focus, sprint_focus = "项目开发+投递", "作品集+面试准备"
    elif goal == "考公":
        build_focus, sprint_focus = "行测分模块刷题", "套题模考+申论"
    elif goal == "出国":
        build_focus, sprint_focus = "语言考试+科研", "文书+网申"
    else:
        build_focus, sprint_focus = "两条小路试错", "收敛方向+一次反馈"

    return pd.DataFrame(
        [
            ("启动", 1, 3, "补基础+定方向"),
            ("建设", 4, 10, build_focus),
            ("冲刺", 11, 14, sprint_focus),
            ("复盘", 15, 16, "复盘+定下学期"),
        ],
        columns=["阶段", "开始", "结束", "重点"],
    )


def roadmap_tasks(p: dict) -> pd.DataFrame:
    """四年路线：1-8 表示大一上到大四下。"""
    main_focus = {
        "考研": "考研复习主线",
        "就业": "实习+项目主线",
        "考公": "行测申论主线",
        "出国": "语言+申请主线",
    }.get(p["goal"], "试错+收敛方向")

    return pd.DataFrame(
        [
            ("基础期", 1, 2, "基础课+小作品"),
            ("验证期", 3, 4, "竞赛/项目验证"),
            ("主攻期", 5, 6, main_focus),
            ("收官期", 7, 8, "毕设+落地"),
        ],
        columns=["阶段", "开始", "结束", "重点"],
    )


def make_gantt(df: pd.DataFrame, max_x: int, height: int, x_title: str,
               rule_at: float | None = None) -> alt.Chart:
    """横向条形甘特图：阶段写在条内，悬停看重点，rule_at 标出当前位置。

    每个刻度代表一个周/学期，条形用 [开始-0.5, 结束+0.5] 覆盖整个区间；
    过窄的条形把标签放到条外，避免文字溢出成白字看不见。
    """
    df = df.assign(
        frac=(df["结束"] - df["开始"]) / max_x,
        x0=df["开始"] - 0.5,
        x1=df["结束"] + 0.5,
    )
    base = alt.Chart(df).encode(
        y=alt.Y(
            "阶段:N", sort=None, title=None,
            axis=alt.Axis(labelAngle=0, labelFontSize=12, labelPadding=8, domain=False, ticks=False),
        )
    )
    bars = base.mark_bar(cornerRadius=3, size=22).encode(
        x=alt.X(
            "x0:Q", title=x_title,
            scale=alt.Scale(domain=[0.45, max_x + 0.55], nice=False),
            axis=alt.Axis(values=list(range(1, max_x + 1)), format="d", labelFontSize=11,
                          titleFontSize=11, titlePadding=8, grid=True,
                          gridDash=[2, 4], gridColor="#E4E3DD"),
        ),
        x2="x1:Q",
        color=alt.Color(
            "阶段:N",
            scale=alt.Scale(domain=list(df["阶段"]), range=PHASE_COLORS),
            legend=None,
        ),
        tooltip=[
            alt.Tooltip("阶段:N", title="阶段"),
            alt.Tooltip("开始:Q", title="开始"),
            alt.Tooltip("结束:Q", title="结束"),
            alt.Tooltip("重点:N", title="重点"),
        ],
    )
    labels_in = base.transform_filter("datum.frac >= 0.1").mark_text(
        dx=7, align="left", baseline="middle", color="#FFFFFF", fontSize=11, fontWeight=500,
    ).encode(x=alt.X("x0:Q"), text="重点:N")
    labels_out = base.transform_filter("datum.frac < 0.1").mark_text(
        dx=-8, align="right", baseline="middle", color="#1A1B1C", fontSize=11,
    ).encode(x=alt.X("x0:Q"), text="重点:N")
    chart = bars + labels_in + labels_out

    if rule_at:
        rule_df = pd.DataFrame({"开始": [rule_at]})
        rule = alt.Chart(rule_df).mark_rule(
            strokeDash=[4, 3], color="#9A6A2F", size=1.5
        ).encode(x=alt.X("开始:Q"))
        chart = chart + rule

    return chart.properties(height=height, width="container")


init_state()
p = st.session_state.profile
score = completeness(p)

# ---------------------------------------------------------------- 侧边栏：画像输入

with st.sidebar:
    st.header("我的画像")
    st.caption("这三个决定规划口径")

    p["grade"] = st.radio("年级 / 学期", ["大一", "大二", "大三", "大四"], horizontal=True)
    p["major"] = st.selectbox(
        "专业", ["软件工程", "计算机科学", "电子信息", "数学", "汉语言文学", "其他"]
    )
    p["goal"] = st.selectbox("目标方向", ["未定", "考研", "就业", "考公", "出国"])

    with st.expander("学业档案（选填，越全越准）", expanded=False):
        p["gpa"] = st.number_input("GPA", 0.0, 5.0, float(p["gpa"]), 0.1)
        p["hours"] = st.slider("每周可投入学习时间（小时）", 0, 40, int(p["hours"]))
        p["city"] = st.text_input("意向城市", p["city"])
        p["skills"] = st.multiselect(
            "已掌握", ["C/C++", "Python", "Java", "Git", "数据结构", "数据库", "前端", "英语六级"]
        )

    st.divider()
    st.progress(min(score, 100) / 100, text=f"画像完整度 {score}%")
    st.caption("还缺什么会直接写在这里，比让用户干等更有用。" if score < 100 else "画像已齐，可以生成报告了。")

# ---------------------------------------------------------------- 主区：状态条

left, right = st.columns([3, 1])
with left:
    st.subheader("学业与生涯规划工作台")
    st.caption(f"{p['grade']} · {p['major']} · 目标：{p['goal']} · 完整度 {score}%")
with right:
    generate = st.button(
        "生成规划报告",
        type="primary",
        use_container_width=True,
        disabled=score < 60,
        help="完整度低于 60% 时先补齐画像，否则报告会过于泛化" if score < 60 else None,
    )

# ---------------------------------------------------------------- 底部输入栏（常驻；先于视图控件处理，避免修改已实例化的 widget）

ss = st.session_state
ss.setdefault("view", "对话")

question = st.chat_input("说说你的困惑，例如：大三该考研还是实习？")
if question:
    ss.view = "对话"  # 在报告页提问时自动回到对话视图，否则看不到回答
    ss.messages.append({"role": "user", "content": question})
    with st.spinner("正在结合你的画像分析…"):
        answer = call_model(question, p)
    ss.messages.append(
        {"role": "assistant", "content": answer,
         "source": f"依据：{p['grade']}／{p['goal']}／每周 {p['hours']} 小时"}
    )
    st.rerun()

# ---------------------------------------------------------------- 主区：视图切换（分段控件，状态可持久）

if generate:
    ss.view = "规划报告"  # 点生成即跳到报告视图，避免用户找不到结果

view_cols = st.columns([1, 1, 1, 4])
for idx, name in enumerate(["对话", "规划报告", "里程碑"]):
    with view_cols[idx]:
        if st.button(
            name,
            key=f"nav_{name}",
            type="primary" if ss.view == name else "secondary",
            use_container_width=True,
        ):
            ss.view = name
            st.rerun()
view = ss.view

if view == "对话":
    if not ss.messages:
        st.info("从一句话开始：说清你的年级、专业和纠结的点，建议会更准。")
    for msg in ss.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and msg.get("source"):
                st.caption(msg["source"])

elif view == "规划报告":
    if generate:
        with st.status("正在整理你的规划路线…", expanded=True) as status:
            st.write("正在匹配课程主线…")
            time.sleep(0.5)
            st.write("正在排学期节奏…")
            time.sleep(0.5)
            st.write("正在生成风险与备选…")
            ss.report = build_report(p)
            status.update(label="报告已生成", state="complete", expanded=False)
        st.rerun()

    if ss.report:
        st.markdown(ss.report)
        st.download_button(
            "下载 Markdown",
            ss.report,
            file_name=f"{p['major']}_规划报告.md",
            mime="text/markdown",
        )
    else:
        st.caption("点击右上角「生成规划报告」，结果会固定在这里，切视图不会丢。")

else:
    if ss.report:
        st.markdown("##### 本学期 16 周节奏")
        st.altair_chart(make_gantt(semester_tasks(p), 16, 170, "周次"))
        st.caption("横轴为周次，条形内的字是该阶段主线；悬停可看起止周与重点。")

        st.markdown("##### 四年路线")
        st.altair_chart(
            make_gantt(
                roadmap_tasks(p), 8, 170, "学期（1 = 大一上，8 = 大四下）",
                rule_at=GRADE_TO_SEMESTER.get(p["grade"], 1) - 0.5,
            )
        )
        st.caption(f"虚线对齐「{p['grade']}」的当前学期；目标方向为「{p['goal']}」时，主攻期主线随目标切换。")

        with st.expander("换成清单看（可直接抄进计划表）"):
            st.table([
                {"阶段": row.阶段, "周次": f"第 {row.开始}-{row.结束} 周", "重点": row.重点}
                for row in semester_tasks(p).itertuples()
            ])
    else:
        st.caption("生成规划报告后，这里会出现 16 周甘特图与四年路线，展示时可直接用。")
