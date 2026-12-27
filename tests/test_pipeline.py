#!/usr/bin/env python3
"""
End-to-End Automated Test Suite for FinalSolu-Exam
Tests:
  1. setup.py auto-path detection & three-platform config generation
  2. CLI mode: init -> add-chapter -> add-questions -> strict check -> full 10-paper build
  3. Zero-dependency Stdio MCP Server (--mcp): NDJSON & Content-Length framing + all 5 tools
  4. Generates a realistic playable demo HTML in dist/demo_计算机网络_期末复习软件.html
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAM_TOOL = ROOT / "core" / "exam_tool.py"
SETUP_PY = ROOT / "setup.py"


def run_cli(args: list[str], expect_code: int = 0) -> dict:
    proc = subprocess.run(
        [sys.executable, str(EXAM_TOOL)] + args,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc.returncode == expect_code, (
        f"CLI failed (expected {expect_code}, got {proc.returncode})\n"
        f"CMD: {args}\nSTDOUT: {proc.stdout}\nSTDERR: {proc.stderr}"
    )
    return json.loads(proc.stdout)


def make_sample_chapters() -> list[dict]:
    return [
        {
            "id": "ch1",
            "title": "第一章 计算机网络概述与体系结构",
            "overview": "期末必考基础章（约占15分）：牢记五层协议体系结构、各层PDU名称及四大时延公式。",
            "tr": {
                "title": "Chapter 1: Computer Networks Overview & Layered Architecture",
                "overview": "Core exam foundation (~15%): memorize the 5-layer protocol stack, PDU names, and the four delay formulas.",
            },
            "visuals": [
                {
                    "type": "mindmap",
                    "title": "第一章核心考点思维导图",
                    "root": {
                        "label": "计算机网络概述",
                        "children": [
                            {"label": "体系结构", "children": [{"label": "OSI七层"}, {"label": "TCP/IP四层"}, {"label": "五层协议"}]},
                            {"label": "性能指标", "children": [{"label": "速率与带宽"}, {"label": "四大时延"}]},
                            {"label": "交换方式", "children": [{"label": "电路交换"}, {"label": "分组交换"}]},
                        ],
                    },
                    "tr": {
                        "title": "Ch1 Core Exam Mindmap",
                        "root": {
                            "label": "Network Overview",
                            "children": [
                                {"label": "Architecture", "children": [{"label": "OSI 7-Layer"}, {"label": "TCP/IP 4-Layer"}, {"label": "5-Layer Stack"}]},
                                {"label": "Metrics", "children": [{"label": "Rate & Bandwidth"}, {"label": "Four Delays"}]},
                                {"label": "Switching", "children": [{"label": "Circuit Switching"}, {"label": "Packet Switching"}]},
                            ],
                        },
                    },
                }
            ],
            "topics": [
                {
                    "id": "ch1-t1",
                    "title": "1.1 五层协议体系结构与数据封装",
                    "summary": "选择题高频考点：准确对应每一层的名称、PDU单位与典型设备/协议。",
                    "visuals": [
                        {
                            "type": "comparison_table",
                            "title": "五层协议体系结构速记对照表",
                            "headers": ["层次", "传输单位(PDU)", "典型协议", "典型设备"],
                            "rows": [
                                ["应用层", "报文 (Message)", "HTTP, DNS, SMTP", "主机/网关"],
                                ["运输层", "报文段 (Segment)", "TCP, UDP", "主机"],
                                ["网络层", "分组 / IP数据报", "IP, ICMP, OSPF", "路由器"],
                                ["数据链路层", "帧 (Frame)", "PPP, CSMA/CD", "交换机、网桥"],
                                ["物理层", "比特 (Bit)", "曼彻斯特编码", "集线器、中继器"],
                            ],
                            "tr": {
                                "title": "5-Layer Protocol Stack Quick Table",
                                "headers": ["Layer", "PDU", "Key Protocols", "Key Devices"],
                                "rows": [
                                    ["Application", "Message", "HTTP, DNS, SMTP", "Host / Gateway"],
                                    ["Transport", "Segment", "TCP, UDP", "End Host"],
                                    ["Network", "Packet / Datagram", "IP, ICMP, OSPF", "Router"],
                                    ["Data Link", "Frame", "PPP, CSMA/CD", "Switch, Bridge"],
                                    ["Physical", "Bit", "Manchester Coding", "Hub, Repeater"],
                                ],
                            },
                        }
                    ],
                    "points": [
                        {
                            "id": "ch1-t1-p1",
                            "title": "五层协议与PDU速记",
                            "source_ref": "Lecture 1 PPT · Slides 12–19（体系结构与数据封装）",
                            "priority": "high",
                            "intuition": "把发网络数据想象成寄国际快递：你写好信纸（应用层报文）→ 装进带收件人电话的信封（运输层报文段）→ 贴上国家城市邮编（网络层分组）→ 塞进货车集装箱（数据链路层帧）→ 变成公路上跑的电光信号（物理层比特）。每下一层就多包一层外壳！",
                            "cram_note": "自顶向下五层及PDU：应用(报文) → 运输(报文段) → 网络(分组) → 数据链路(帧) → 物理(比特)。设备：交换机L2、路由器L3、集线器L1。",
                            "formulas": [
                                {"name": "先验概率（自动印刷分式示例）", "formula": "P(c) = N_c / N_total", "meaning": "即使源数据写成斜杠，软件也自动印刷为上下真分式与完整下标", "tr": {"name": "Prior Probability", "meaning": "Automatically typeset as vertical stacked fraction with full subscript"}},
                                {"name": "香农公式（极限信道容量）", "formula": "C = W \\log_2(1 + \\frac{S}{N})", "meaning": "W 为带宽(Hz)，S/N 为信噪比", "tr": {"name": "Shannon Capacity Formula", "meaning": "W is bandwidth (Hz), S/N is signal-to-noise ratio"}},
                                {"name": "朴素贝叶斯连乘决策（堆叠上下限示例）", "formula": "\\hat{c} = \\arg\\max_{c \\in C} P(c) \\prod_{i=1}^{n} P(w_i \\mid c)", "meaning": "演示 arg max 与 ∏ 上下限标准教材堆叠排版", "tr": {"name": "Naive Bayes MAP Decision", "meaning": "Stacked limits on arg max and product operator"}},
                            ],
                            "content": "1. 基础定位：计算机网络为了把复杂通信拆解给不同软硬件协作，按功能自顶向下划为五层。\n2. 各层 PDU 名称：应用层(报文) → 运输层(报文段) → 网络层(分组/IP数据报) → 数据链路层(帧) → 物理层(比特)。\n3. 高频设备对应：物理层(集线器/中继器)、数据链路层(交换机/网桥)、网络层(路由器)。",
                            "keywords": ["应用层", "运输层", "网络层", "数据链路层", "物理层", "PDU"],
                            "memory_hook": "顺口溜：「应运网数物，报段分帧比」—— 5秒背牢绝不串层！",
                            "solution_method": "选择题秒杀法：① 先看题干问的是“协议”还是“设备”还是“传输单位(PDU)”；② 用“应运网数物-报段分帧比”直接定位层次；③ 排除跨层干扰项（如交换机=链路层、路由器=网络层）。",
                            "exam_trap": "交换机工作在数据链路层，路由器在网络层，集线器在物理层，切勿混淆！",
                            "tr": {
                                "title": "5-Layer Protocol Stack & PDUs",
                                "source_ref": "Lecture 1 PPT · Slides 12–19 (Layered Architecture)",
                                "intuition": "Think of sending a network message like shipping an international parcel: you write a letter (Message), put it in an envelope with phone numbers (Segment), add a postal address (Packet), load it onto a local truck container (Frame), and transmit signals on the road (Bits).",
                                "cram_note": "Top-down: Application(Message) -> Transport(Segment) -> Network(Packet) -> Data Link(Frame) -> Physical(Bit). Switch=L2, Router=L3, Hub=L1.",
                                "content": "Top-down: Application (Message) -> Transport (Segment) -> Network (Packet/Datagram) -> Data Link (Frame) -> Physical (Bit).",
                                "keywords": ["Application Layer", "Transport Layer", "Network Layer", "Data Link Layer", "Physical Layer", "PDU"],
                                "memory_hook": "Mnemonic: All Tigers Need Dry Food -> Message, Segment, Packet, Frame, Bit!",
                                "solution_method": "MCQ shortcut: (1) Check whether the question asks for protocol, device, or PDU; (2) Map directly to the 5-layer table; (3) Eliminate cross-layer traps (Switch=L2, Router=L3).",
                                "exam_trap": "Switches operate at Data Link Layer (L2), Routers at Network Layer (L3), Hubs at Physical Layer (L1).",
                            },
                            "visual": {
                                "type": "animation_steps",
                                "title": "数据自顶向下封装过程动态演示",
                                "steps": [
                                    {"label": "1. 应用层", "badge": "报文", "detail": "用户应用产生原始数据报文（如 HTTP 请求）。"},
                                    {"label": "2. 运输层", "badge": "报文段", "detail": "添加 TCP/UDP 首部（含源端口与目的端口号）。"},
                                    {"label": "3. 网络层", "badge": "分组", "detail": "添加 IP 首部（含源 IP 与目的 IP 地址），负责路由选路。"},
                                    {"label": "4. 数据链路层", "badge": "帧", "detail": "添加 MAC 帧头与 FCS 帧尾校验，实现相邻节点传输。"},
                                    {"label": "5. 物理层", "badge": "比特流", "detail": "将帧转为电信号/光信号比特流在物理信道上传输。"},
                                ],
                            },
                        },
                        {
                            "id": "ch1-t1-p2",
                            "title": "电路交换 vs 分组交换",
                            "content": "电路交换：建立连接→通话→释放连接，独占链路资源，实时性强但利用率低。\n分组交换：存储转发，按需动态分配带宽，线路利用率高但存在排队时延。",
                            "keywords": ["电路交换", "分组交换", "存储转发", "资源独占"],
                            "memory_hook": "电路像「包车直达」，分组像「快递拼单分箱走」。",
                            "exam_trap": "分组交换不需要事先建立物理专用通路，但每个分组必须携带首部控制信息。",
                            "visual": {
                                "type": "cards",
                                "title": "交换方式速记闪卡",
                                "cards": [
                                    {"front": "电路交换最大缺点？", "back": "整个通信期间独占链路，计算机数据突发传输时信道利用率极低。"},
                                    {"front": "分组交换核心机制？", "back": "「存储转发」：报文切分为分组，加首部独立选路，高效共享链路。"},
                                ],
                            },
                        },
                    ],
                },
                {
                    "id": "ch1-t2",
                    "title": "1.2 计算机网络四大时延",
                    "summary": "名词解释与计算题高频区：区分发送时延与传播时延的分子分母！",
                    "points": [
                        {
                            "id": "ch1-t2-p1",
                            "title": "四大时延组成与公式",
                            "formulas": [
                                {"name": "发送时延公式", "formula": "T_{send} = \\frac{L}{R}", "meaning": "L 为数据帧长度(bit)，R 为发送速率(bit/s)"},
                                {"name": "传播时延公式", "formula": "T_{prop} = \\frac{d}{v}", "meaning": "d 为信道长度(m)，v 为电磁波传播速率(m/s)"},
                            ],
                            "content": "总时延 = 发送时延 + 传播时延 + 处理时延 + 排队时延。\n• 发送时延 = 数据帧长度(bit) / 发送速率(bit/s)\n• 传播时延 = 信道长度(m) / 电磁波传播速率(m/s)",
                            "keywords": ["发送时延", "传播时延", "处理时延", "排队时延"],
                            "memory_hook": "「发送看车长÷车速（发出去），传播看路长÷光速（跑过去）」。",
                            "exam_trap": "提高链路带宽（发送速率）只能减小【发送时延】，不能减小【传播时延】！",
                            "visual": {
                                "type": "flowchart",
                                "title": "总时延构成路径",
                                "direction": "horizontal",
                                "nodes": [
                                    {"id": "n1", "label": "发送时延 L/R", "highlight": True},
                                    {"id": "n2", "label": "传播时延 d/v", "highlight": True},
                                    {"id": "n3", "label": "处理时延"},
                                    {"id": "n4", "label": "排队时延"},
                                ],
                                "edges": [
                                    {"from": "n1", "to": "n2", "label": "+"},
                                    {"from": "n2", "to": "n3", "label": "+"},
                                    {"from": "n3", "to": "n4", "label": "+"},
                                ],
                            },
                        }
                    ],
                },
            ],
        },
        {
            "id": "ch2",
            "title": "第二章 运输层（TCP 与 UDP）",
            "overview": "期末大题重灾区（约占30分）：TCP三次握手、四次挥手、拥塞控制四大算法必背。",
            "visuals": [
                {
                    "type": "svg",
                    "title": "TCP 三次握手核心标志位示意",
                    "svg": (
                        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 520 200' width='520' height='200'>"
                        "<rect x='30' y='18' width='110' height='34' rx='8' fill='#4F46E5'/>"
                        "<text x='85' y='40' text-anchor='middle' fill='#fff' font-size='13' font-weight='700'>客户端 Client</text>"
                        "<rect x='380' y='18' width='110' height='34' rx='8' fill='#0EA5E9'/>"
                        "<text x='435' y='40' text-anchor='middle' fill='#fff' font-size='13' font-weight='700'>服务端 Server</text>"
                        "<line x1='85' y1='52' x2='85' y2='185' stroke='#94A3B8' stroke-width='2' stroke-dasharray='5,4'/>"
                        "<line x1='435' y1='52' x2='435' y2='185' stroke='#94A3B8' stroke-width='2' stroke-dasharray='5,4'/>"
                        "<line x1='90' y1='78' x2='426' y2='96' stroke='#4F46E5' stroke-width='2.5'/>"
                        "<text x='260' y='78' text-anchor='middle' fill='#4F46E5' font-size='12' font-weight='700'>① SYN=1, seq=x</text>"
                        "<line x1='430' y1='116' x2='94' y2='134' stroke='#0EA5E9' stroke-width='2.5'/>"
                        "<text x='260' y='117' text-anchor='middle' fill='#0EA5E9' font-size='12' font-weight='700'>② SYN=1, ACK=1, seq=y, ack=x+1</text>"
                        "<line x1='90' y1='156' x2='426' y2='174' stroke='#10B981' stroke-width='2.5'/>"
                        "<text x='260' y='157' text-anchor='middle' fill='#059669' font-size='12' font-weight='700'>③ ACK=1, seq=x+1, ack=y+1</text>"
                        "</svg>"
                    ),
                }
            ],
            "topics": [
                {
                    "id": "ch2-t1",
                    "title": "2.1 TCP 连接管理与拥塞控制",
                    "summary": "主观题必背：三次握手防失效连接请求，拥塞控制四大步骤。",
                    "points": [
                        {
                            "id": "ch2-t1-p1",
                            "title": "TCP 三次握手的原因",
                            "content": "防止已失效的连接请求报文段突然又传送到了服务端，导致服务端误建立连接而白白浪费资源；同时双方确认彼此的发送与接收能力正常并同步初始序列号。",
                            "keywords": ["三次握手", "SYN", "ACK", "已失效连接请求", "资源浪费"],
                            "memory_hook": "两句话拿满分：「防旧请求复活浪资源」+「双向收发确认同步号」。",
                            "exam_trap": "第三次握手可以携带应用层数据，前两次握手（SYN报文）不能携带数据。",
                        },
                        {
                            "id": "ch2-t1-p2",
                            "title": "TCP 拥塞控制四大算法",
                            "source_ref": "Lecture 5 PPT · Slides 24–36（TCP Congestion Control）",
                            "priority": "high",
                            "intuition": "把网络带宽想象成一条不知道限速的高速公路：刚上路先油门翻倍试探（慢开始），到了安全线后改成一点点加速（拥塞避免），一旦发现前方小堵车（3个重复ACK）马上补发并把车速减半（快重传+快恢复），如果彻底堵死超时就重头起步！",
                            "cram_note": "慢开始(cwnd×2至ssthresh) → 拥塞避免(+1/RTT) → 3个重复ACK触发快重传与快恢复(ssthresh=cwnd/2, cwnd=新ssthresh)；超时则cwnd归1。",
                            "formulas": [
                                {"name": "TCP 拥塞门限更新", "formula": "ssthresh_{new} = \\frac{cwnd}{2}", "meaning": "发生丢包（超时或3个重复ACK）时门限均减半"},
                            ],
                            "content": "1. 慢开始（指数增长，cwnd翻倍直至ssthresh）\n2. 拥塞避免（线性加法增大，每RTT加1）\n3. 快重传（收到3个重复ACK立即重传，不等超时）\n4. 快恢复（ssthresh减半，cwnd设为新ssthresh后进入拥塞避免）",
                            "keywords": ["慢开始", "拥塞避免", "快重传", "快恢复", "cwnd", "ssthresh"],
                            "memory_hook": "口诀：「慢指数、避加一、三重复快重传、减半快恢复」。",
                            "solution_method": "计算/画图大题三步走：① 列表写轮次 RTT、当前 cwnd、当前 ssthresh；② 判断拐点：未达门限翻倍，达门限后 +1；③ 看丢包类型：超时→门限减半且 cwnd 归 1；3次重复ACK→门限减半且 cwnd 直接等于新门限！",
                            "exam_trap": "超时重传时 cwnd 必须降为 1 重新慢开始；3个重复ACK触发快恢复时 cwnd 降为减半后的 ssthresh！",
                            "visual": {
                                "type": "timeline",
                                "title": "TCP 拥塞控制状态切换",
                                "steps": [
                                    {"label": "慢开始", "badge": "指数 ×2", "detail": "cwnd 从 1 起每 RTT 翻倍，直到达到门限 ssthresh。"},
                                    {"label": "拥塞避免", "badge": "线性 +1", "detail": "cwnd 超过 ssthresh 后每 RTT 仅 +1，缓慢探测带宽。"},
                                    {"label": "快重传", "badge": "3个重复ACK", "detail": "不等待超时计时器，立即重传丢失报文段。"},
                                    {"label": "快恢复", "badge": "cwnd减半", "detail": "ssthresh = cwnd/2，cwnd = ssthresh，直接进拥塞避免。"},
                                ],
                            },
                        },
                    ],
                }
            ],
        },
    ]


def make_sample_questions(blueprint: list[dict], target_papers: int = 10) -> list[dict]:
    """Generate clean realistic questions matching 10x blueprint counts."""
    kp_cycle = ["ch1-t1-p1", "ch1-t1-p2", "ch1-t2-p1", "ch2-t1-p1", "ch2-t1-p2"]
    ch_of = lambda kp: kp.split("-")[0]
    tp_of = lambda kp: "-".join(kp.split("-")[:2])

    questions = []
    qid = 1

    # Single choice templates
    choice_bank = [
        ("在五层协议体系结构中，数据链路层的协议数据单元(PDU)称为？", ["A. 应用报文(Message)", "B. 运输报文段(Segment)", "C. 网络分组(Packet)", "D. 链路数据帧(Frame)"], "D", "ch1-t1-p1", "口诀「报段分帧比」，数据链路层对应帧。"),
        ("路由器在转发数据包时主要依据目的地址查表，它工作在五层体系结构的哪一层？", ["A. 物理层（比特电信号转发）", "B. 数据链路层（按MAC帧转发）", "C. 网络层（按IP分组选路）", "D. 运输层（按端口号复用）"], "C", "ch1-t1-p1", "路由器依据 IP 地址转发分组，工作在网络层。"),
        ("关于分组交换的核心工作机制与资源分配特点，以下说法正确的是？", ["A. 通信前必须建立独占物理电路并持续占用", "B. 按存储转发方式传输并动态按需共享带宽", "C. 转发分组时无需携带任何控制首部与地址", "D. 在突发数据通信时线路利用率低于电路交换"], "B", "ch1-t1-p2", "分组交换核心是存储转发、动态共享链路。"),
        ("若其他物理条件不变，将链路的发送速率（带宽）翻倍，最直接减小下列哪种时延？", ["A. 传播时延（信号在介质跑过距离所需时间）", "B. 发送时延（将整个数据帧推入链路所需时间）", "C. 排队时延（分组在路由器缓冲区等待时间）", "D. 处理时延（路由器检错与查表转发的时间）"], "B", "ch1-t2-p1", "发送时延 = 帧长 / 发送速率；传播时延只与距离和波速有关。"),
        ("在 TCP 拥塞控制机制中，发送方连续收到多少个对同一报文段的重复 ACK 时会立即触发快重传？", ["A. 连续收到 1 个重复 ACK 立即重传", "B. 连续收到 2 个重复 ACK 立即重传", "C. 连续收到 3 个重复 ACK 立即重传", "D. 连续收到 4 个重复 ACK 立即重传"], "C", "ch2-t1-p2", "口诀：三重复快重传。"),
        ("TCP 建立连接采用三次握手，第三次握手由客户端发往服务端的报文段标志位设置为？", ["A. 仅设置 SYN=1 且 ACK=0（发起同步）", "B. 同时设置 SYN=1 且 ACK=1（同步确认）", "C. 仅设置 ACK=1 且不设 SYN（确认建链）", "D. 同时设置 FIN=1 且 ACK=1（请求断链）"], "C", "ch2-t1-p1", "第三次握手为客户端确认：ACK=1，且可携带数据。"),
    ]
    sc_need = next(b["count_per_paper"] for b in blueprint if b["type"] == "single_choice") * target_papers
    for i in range(sc_need):
        stem, opts, ans, kp, exp = choice_bank[i % len(choice_bank)]
        suffix = "" if i < len(choice_bank) else f"（变式巩固 #{i + 1}）"
        questions.append({
            "id": f"q{qid:03d}",
            "type": "single_choice",
            "type_label": "选择题",
            "grading_mode": "auto",
            "origin": "source" if i < 3 else ("web_sourced" if i < 6 else "ai_generated"),
            "chapter_id": ch_of(kp),
            "topic_id": tp_of(kp),
            "kp_ids": [kp],
            "stem": stem + suffix,
            "options": opts,
            "answer": ans,
            "explanation": exp,
            "points": 2,
            "tr": {
                "stem": f"[EN Translation] {stem}{suffix}",
                "options": [f"{o} (EN)" for o in opts],
                "explanation": f"[EN Note] {exp}",
            } if i < 6 else None,
        })
        if questions[-1]["tr"] is None:
            del questions[-1]["tr"]
        qid += 1

    # Term definitions
    term_bank = [
        ("请简述「分组交换」的含义。", "将待发送报文划分为若干较短的分组，每个分组加上控制首部后，由节点采用存储转发方式动态共享链路进行传输的交换方式。", ["报文切分为分组并添加首部", "采用存储转发机制", "动态按需共享链路带宽"], "ch1-t1-p2"),
        ("请解释「发送时延」与「传播时延」。", "发送时延是主机或路由器发送数据帧所需时间（帧长/发送速率）；传播时延是电磁波在信道中传播一定距离所需时间（信道长度/传播速率）。", ["发送时延 = 帧长 / 发送速率", "传播时延 = 信道长度 / 传播速率"], "ch1-t2-p1"),
        ("请解释 TCP 中的「快重传」。", "发送方只要连续收到三个对同一报文段的重复确认(ACK)，就立即重传对方尚未收到的报文段，而不必等待重传计时器超时。", ["连续收到3个重复ACK", "立即重传丢失报文段", "不必等待超时"], "ch2-t1-p2"),
    ]
    td_need = next(b["count_per_paper"] for b in blueprint if b["type"] == "term_definition") * target_papers
    for i in range(td_need):
        stem, ans, sps, kp = term_bank[i % len(term_bank)]
        suffix = "" if i < len(term_bank) else f"（巩固变式 #{i + 1}）"
        questions.append({
            "id": f"q{qid:03d}",
            "type": "term_definition",
            "type_label": "名词解释",
            "grading_mode": "rubric",
            "origin": "source" if i == 0 else "ai_generated",
            "chapter_id": ch_of(kp),
            "topic_id": tp_of(kp),
            "kp_ids": [kp],
            "stem": stem + suffix,
            "answer": ans,
            "scoring_points": sps,
            "explanation": "背诵核心采分关键词即可拿满。",
            "points": 4,
        })
        qid += 1

    # Subjective
    subj_bank = [
        ("为什么 TCP 建立连接需要三次握手而不是两次握手？", "主要是为了防止已失效的连接请求报文段突然又传送到了服务端，导致服务端误认为客户端发起了新连接而建立无效连接、白白浪费资源；同时通过三次握手可确认双方收发能力正常并完成初始序号同步。", ["防止已失效的连接请求报文段突然到达服务端", "避免服务端单方面建立连接浪费资源", "确认双方收发能力并同步序列号"], "ch2-t1-p1"),
        ("简述 TCP 拥塞控制的四个核心算法及其窗口变化规律。", "1. 慢开始：cwnd 从1开始指数增长直至达到 ssthresh；2. 拥塞避免：超过 ssthresh 后每 RTT 线性加1；3. 快重传：收到3个重复ACK立即重传；4. 快恢复：ssthresh减半并将cwnd设为新ssthresh后转入拥塞避免。", ["慢开始：cwnd 指数增长至 ssthresh", "拥塞避免：cwnd 线性加1", "快重传：3个重复ACK立即重传", "快恢复：ssthresh与cwnd减半并进拥塞避免"], "ch2-t1-p2"),
    ]
    sub_need = next(b["count_per_paper"] for b in blueprint if b["type"] == "subjective") * target_papers
    for i in range(sub_need):
        stem, ans, sps, kp = subj_bank[i % len(subj_bank)]
        suffix = "" if i < len(subj_bank) else f"（场景变式 #{i + 1}）"
        questions.append({
            "id": f"q{qid:03d}",
            "type": "subjective",
            "type_label": "主观题",
            "grading_mode": "rubric",
            "origin": "source" if i == 0 else "ai_generated",
            "chapter_id": ch_of(kp),
            "topic_id": tp_of(kp),
            "kp_ids": [kp],
            "stem": stem + suffix,
            "answer": ans,
            "scoring_points": sps,
            "explanation": "按采分点分条作答最容易拿满分。",
            "points": 10,
        })
        qid += 1

    return questions


def test_setup_auto_path() -> None:
    proc = subprocess.run([sys.executable, str(SETUP_PY)], capture_output=True, text=True, encoding="utf-8")
    assert proc.returncode == 0, f"setup.py failed: {proc.stdout}\n{proc.stderr}"

    mcp_cfg = json.loads((ROOT / "mcp_config.json").read_text(encoding="utf-8"))
    srv = mcp_cfg["mcpServers"]["finalsolu-exam-builder"]
    assert Path(srv["args"][0]).resolve() == EXAM_TOOL.resolve()
    assert srv["args"][1] == "--mcp"

    dsh_yml = (ROOT / "adapters" / "dsh" / "cordis.patch.yml").read_text(encoding="utf-8")
    assert str(EXAM_TOOL.resolve()).replace("\\", "/") in dsh_yml

    assert (ROOT / "dist" / "chatgpt-pack.zip").is_file()
    print("[PASS] 1/3 setup.py auto-path detection & three-platform config generation")


def test_cli_pipeline_and_demo() -> None:
    blueprint = [
        {"type": "single_choice", "label": "选择题", "count_per_paper": 3, "points_each": 2},
        {"type": "term_definition", "label": "名词解释", "count_per_paper": 2, "points_each": 4},
        {"type": "subjective", "label": "主观题", "count_per_paper": 2, "points_each": 10},
    ]
    patterns = [
        {
            "id": "pat_standard",
            "name": "预测逻辑 A · 按章节顺序标准均衡卷",
            "description": "先考第1章五层体系与时延概念，再过渡到第2章 TCP 连接与拥塞控制大题。",
            "tr": {
                "name": "Predicted Pattern A · Chapter-Ordered Balanced Exam",
                "description": "Follows course flow: Ch1 protocol stack & delays first, then Ch2 TCP connection & congestion control."
            },
            "slots": [
                {"type": "single_choice", "label": "选择题", "count": 2, "points_each": 2, "chapter_ids": ["ch1"], "focus_note": "第1-2题：第1章体系结构与交换/时延"},
                {"type": "single_choice", "label": "选择题", "count": 1, "points_each": 2, "chapter_ids": ["ch2"], "focus_note": "第3题：第2章 TCP 核心机制"},
                {"type": "term_definition", "label": "名词解释", "count": 2, "points_each": 4, "chapter_ids": ["ch1", "ch2"], "focus_note": "高频术语速答"},
                {"type": "subjective", "label": "主观题", "count": 2, "points_each": 10, "chapter_ids": ["ch2"], "focus_note": "压轴大题：三次握手与拥塞控制"}
            ]
        },
        {
            "id": "pat_tcp_heavy",
            "name": "预测逻辑 B · 运输层重点强化卷",
            "description": "提高第2章高频大纲重点占比，专门模拟偏重 TCP 机制的考卷排布。",
            "tr": {
                "name": "Predicted Pattern B · Transport-Layer Focus Exam",
                "description": "Heavier weight on Ch2 high-priority TCP mechanisms and congestion control."
            },
            "slots": [
                {"type": "single_choice", "label": "选择题", "count": 1, "points_each": 2, "chapter_ids": ["ch1"], "focus_note": "基础热身：五层模型"},
                {"type": "single_choice", "label": "选择题", "count": 2, "points_each": 2, "chapter_ids": ["ch2"], "focus_note": "运输层高频选择"},
                {"type": "term_definition", "label": "名词解释", "count": 2, "points_each": 4, "kp_ids": ["ch2-t1-p2", "ch1-t2-p1"], "focus_note": "快重传与时延公式"},
                {"type": "subjective", "label": "主观题", "count": 2, "points_each": 10, "kp_ids": ["ch2-t1-p1", "ch2-t1-p2"], "focus_note": "TCP 综合大题"}
            ]
        }
    ]
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        data_file = tmp / "course_data.json"
        bp_file = tmp / "bp.json"
        pat_file = tmp / "patterns.json"
        bp_file.write_text(json.dumps(blueprint, ensure_ascii=False), encoding="utf-8")
        pat_file.write_text(json.dumps(patterns, ensure_ascii=False), encoding="utf-8")

        res = run_cli([
            "init", "--data", str(data_file),
            "--course", "计算机网络",
            "--source-type", "full_plus_outline",
            "--school", "示范高校",
            "--blueprint", str(bp_file),
            "--patterns", str(pat_file),
            "--target-papers", "10",
            "--self-weight", "40",
        ])
        assert res["ok"] is True
        assert res["total_target_questions"] == 70  # (3+2+2)*10

        for idx, ch in enumerate(make_sample_chapters()):
            ch_file = tmp / f"ch{idx + 1}.json"
            ch_file.write_text(json.dumps(ch, ensure_ascii=False), encoding="utf-8")
            cres = run_cli(["add-chapter", "--data", str(data_file), "--file", str(ch_file)])
            assert cres["ok"] is True
            assert cres["has_visual"] is True

        # Strict build MUST fail before 10-paper questions are added
        fail_res = run_cli(["build", "--data", str(data_file)], expect_code=2)
        assert fail_res["ok"] is False
        assert fail_res["total_remaining_needed"] == 70

        # Append all 70 questions (10 papers)
        qs = make_sample_questions(blueprint, target_papers=10)
        q_file = tmp / "qs.json"
        q_file.write_text(json.dumps(qs, ensure_ascii=False), encoding="utf-8")
        qres = run_cli(["add-questions", "--data", str(data_file), "--file", str(q_file)])
        assert qres["ok"] is True
        assert qres["total_remaining_needed"] == 0
        assert qres["ready_for_strict_build"] is True

        # Build demo HTML into dist/
        demo_html = ROOT / "dist" / "demo_计算机网络_期末复习软件.html"
        bres = run_cli(["build", "--data", str(data_file), "--out", str(demo_html)])
        assert bres["ok"] is True
        assert bres["strict_passed"] is True
        html_text = demo_html.read_text(encoding="utf-8")
        assert "/*__COURSE_DATA_JSON__*/null" not in html_text
        assert "五层协议与PDU速记" in html_text
        assert "TCP 三次握手的原因" in html_text
    print(f"[PASS] 2/3 CLI full pipeline & strict 10-paper build -> {demo_html}")


def test_mcp_stdio_server() -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        data_file = str(Path(tmpdir) / "mcp_course.json")
        out_html = str(Path(tmpdir) / "mcp_out.html")

        # --- Subtest A: NDJSON framing (standard MCP 2024-11-05 / 2025-03-26) ---
        proc = subprocess.Popen(
            [sys.executable, str(EXAM_TOOL), "--mcp"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        assert proc.stdin and proc.stdout

        def rpc_ndjson(payload: dict, expect_reply: bool = True) -> dict | None:
            proc.stdin.write((json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8"))
            proc.stdin.flush()
            if not expect_reply:
                return None
            line = proc.stdout.readline()
            return json.loads(line.decode("utf-8"))

        r_init = rpc_ndjson({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}})
        assert r_init["result"]["serverInfo"]["name"] == "finalsolu-exam-builder"
        rpc_ndjson({"jsonrpc": "2.0", "method": "notifications/initialized"}, expect_reply=False)

        r_list = rpc_ndjson({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        tool_names = [t["name"] for t in r_list["result"]["tools"]]
        assert set(tool_names) == {
            "scan_input_folders", "init_course", "upsert_chapter",
            "append_questions", "get_status", "validate_and_build",
            "analyze_study_feedback",
        }

        # Verify outline_only mode & new status counters in MCP init_course
        bp = [{"type": "single_choice", "label": "选择题", "count_per_paper": 1, "points_each": 10}]
        r_c = rpc_ndjson({
            "jsonrpc": "2.0", "id": 3, "method": "tools/call",
            "params": {"name": "init_course", "arguments": {
                "data_file": data_file, "course_name": "MCP大纲联网测试课",
                "source_type": "outline_only", "exam_blueprint": bp, "target_papers": 10
            }},
        })
        assert not r_c["result"]["isError"]

        ch = make_sample_chapters()[0]
        r_ch = rpc_ndjson({
            "jsonrpc": "2.0", "id": 4, "method": "tools/call",
            "params": {"name": "upsert_chapter", "arguments": {"data_file": data_file, "chapter": ch}},
        })
        assert not r_ch["result"]["isError"]

        qs = [
            {
                "id": f"mq{i+1:02d}", "type": "single_choice", "origin": "web_sourced" if i < 3 else "ai_generated",
                "chapter_id": "ch1", "topic_id": "ch1-t1", "kp_ids": ["ch1-t1-p1"],
                "stem": f"测试题 {i+1}", "options": ["A. 1", "B. 2"], "answer": "A",
                "explanation": "解析", "points": 10,
            }
            for i in range(10)
        ]
        r_q = rpc_ndjson({
            "jsonrpc": "2.0", "id": 5, "method": "tools/call",
            "params": {"name": "append_questions", "arguments": {"data_file": data_file, "questions": qs}},
        })
        q_payload = json.loads(r_q["result"]["content"][0]["text"])
        assert q_payload["ready_for_strict_build"] is True

        r_b = rpc_ndjson({
            "jsonrpc": "2.0", "id": 6, "method": "tools/call",
            "params": {"name": "validate_and_build", "arguments": {"data_file": data_file, "output_html": out_html}},
        })
        b_payload = json.loads(r_b["result"]["content"][0]["text"])
        assert b_payload["ok"] is True
        assert Path(out_html).is_file()

        # Verify analyze_study_feedback over MCP
        import base64 as _b64
        sample_state = {
            "selfMastered": {"ch1-t1-p1": True},
            "quizStats": {"mq01": {"attempts": 2, "bestScore": 0, "lastScore": 0}},
            "wrongIds": {"mq01": True},
            "weights": {"self": 40, "quiz": 60},
        }
        sync_b64 = _b64.b64encode(json.dumps(sample_state, ensure_ascii=False).encode("utf-8")).decode("ascii")
        r_fb = rpc_ndjson({
            "jsonrpc": "2.0", "id": 7, "method": "tools/call",
            "params": {"name": "analyze_study_feedback", "arguments": {"data_file": data_file, "sync_code": f"诊断报告\nSYNC_CODE: {sync_b64}"}},
        })
        assert not r_fb["result"]["isError"]
        fb_payload = json.loads(r_fb["result"]["content"][0]["text"])
        assert fb_payload["ok"] is True
        assert len(fb_payload["false_confidence_traps"]) >= 1
        assert fb_payload["false_confidence_traps"][0]["kp_id"] == "ch1-t1-p1"
        assert fb_payload["overall_summary"]["wrong_question_count"] == 1

        proc.stdin.close()
        proc.wait(timeout=5)

        # --- Subtest B: Content-Length framing compatibility ---
        proc2 = subprocess.Popen(
            [sys.executable, str(EXAM_TOOL), "--mcp"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        req_bytes = json.dumps({"jsonrpc": "2.0", "id": 99, "method": "ping"}).encode("utf-8")
        proc2.stdin.write(f"Content-Length: {len(req_bytes)}\r\n\r\n".encode("ascii") + req_bytes)
        proc2.stdin.flush()
        hdr = proc2.stdout.readline().decode("ascii")
        assert hdr.lower().startswith("content-length:")
        length = int(hdr.split(":", 1)[1].strip())
        proc2.stdout.readline()  # blank line
        body = json.loads(proc2.stdout.read(length).decode("utf-8"))
        assert body["id"] == 99 and body["result"] == {}
        proc2.stdin.close()
        proc2.wait(timeout=5)

    print("[PASS] 3/3 Zero-dependency Stdio MCP server (NDJSON + Content-Length + all 5 tools)")


def test_scan_input_folders() -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        h_dir = tmp / "重点"
        k_dir = tmp / "知识点"
        h_dir.mkdir()
        k_dir.mkdir()
        # Placeholder files must be ignored
        (h_dir / "_说明_把重点或大纲放这里.txt").write_text("note", encoding="utf-8")
        (k_dir / "_说明_把完整课件或知识点放这里.txt").write_text("note", encoding="utf-8")

        # 1) Empty
        r0 = run_cli(["scan-inputs", "--root", str(tmp)])
        assert r0["detected_source_type"] == "empty"
        assert r0["skip_source_type_question"] is False

        # 2) Only 知识点/ -> full
        (k_dir / "Day1").mkdir()
        (k_dir / "Day1" / "Practical_1.pdf").write_bytes(b"%PDF-1.4")
        r1 = run_cli(["scan-inputs", "--root", str(tmp)])
        assert r1["detected_source_type"] == "full"
        assert r1["skip_source_type_question"] is True
        assert r1["knowledge_count"] == 1

        # 3) Both 重点/ and 知识点/ -> full_plus_outline
        (h_dir / "期末大纲.md").write_text("# 重点", encoding="utf-8")
        r2 = run_cli(["scan-inputs", "--root", str(tmp)])
        assert r2["detected_source_type"] == "full_plus_outline"
        assert r2["skip_source_type_question"] is True
        assert r2["highlights_count"] == 1 and r2["knowledge_count"] == 1

        # 4) Only 重点/ -> highlights_or_outline
        (k_dir / "Day1" / "Practical_1.pdf").unlink()
        r3 = run_cli(["scan-inputs", "--root", str(tmp)])
        assert r3["detected_source_type"] == "highlights_or_outline"
        assert r3["skip_source_type_question"] is True

    print("[PASS] 4/4 scan_input_folders auto-detection (empty / full / highlights_or_outline / full_plus_outline)")


def test_mcq_longest_answer_bias_audit() -> None:
    """Verify exam_tool.py catches and rejects 'longest option is always correct' MCQ bias."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        data_file = tmp / "bias_course.json"
        bp_file = tmp / "bp.json"
        bp_file.write_text(
            json.dumps([{"type": "single_choice", "label": "选择题", "count_per_paper": 2, "points_each": 5}], ensure_ascii=False),
            encoding="utf-8",
        )
        run_cli(["init", "--data", str(data_file), "--course", "区分度测试", "--blueprint", str(bp_file), "--target-papers", "6"])
        ch_file = tmp / "ch1.json"
        ch_file.write_text(json.dumps(make_sample_chapters()[0], ensure_ascii=False), encoding="utf-8")
        run_cli(["add-chapter", "--data", str(data_file), "--file", str(ch_file)])

        # 12 biased MCQs where B is verbose (60+ chars) and A/C/D are lazy 5-char distractors!
        biased_qs = [
            {
                "id": f"bq{i+1:02d}",
                "type": "single_choice",
                "origin": "ai_generated",
                "kp_ids": ["ch1-t1-p1"],
                "stem": f"测试区分度题 {i+1}",
                "options": [
                    "A. 短错项一",
                    "B. 这是一个故意写得非常非常详细、字数明显远超其他所有干扰项的唯一正确解释选项（用于验证防偷懒质检）",
                    "C. 短错项二",
                    "D. 以上都不对",
                ],
                "answer": "B",
                "explanation": "解析",
                "points": 5,
            }
            for i in range(12)
        ]
        qf = tmp / "bq.json"
        qf.write_text(json.dumps(biased_qs, ensure_ascii=False), encoding="utf-8")
        qres = run_cli(["add-questions", "--data", str(data_file), "--file", str(qf)])
        assert qres["mcq_quality_audit"]["longest_is_correct_rate"] == 1.0
        assert len(qres["mcq_quality_audit"]["longest_answer_bias_ids"]) == 12

        # Strict build MUST reject this biased question bank!
        bres = run_cli(["build", "--data", str(data_file)], expect_code=2)
        assert bres["ok"] is False
        assert any("区分度" in iss for iss in bres["issues"])
    print("[PASS] 5/5 MCQ longest-answer bias programmatic auditor & strict build rejection")


def test_formula_and_svg_runtime() -> None:
    """Execute actual JS formula typesetter & mindmap/flowchart SVG layout in Node.js."""
    html = (ROOT / "core" / "app_template.html").read_text(encoding="utf-8")
    m_math = re.search(r"const LATEX_SYMBOLS[\s\S]*?function renderRichText[\s\S]*?\n      \}", html)
    m_svg = re.search(r"function pickVisPairText[\s\S]*?function buildFlowchartSVG[\s\S]*?\n      \}", html)
    assert m_math and m_svg, "Could not extract JS renderers from app_template.html"

    js_probe = (
        "const esc = s => String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\"/g,'&quot;');\n"
        + m_math.group(0) + "\n"
        + m_svg.group(0) + "\n"
        + r"""
const f1 = formatLatexCore('P(c) = N_c / N_total');
if (!f1.includes('math-frac') || !f1.includes('N<sub>c</sub>') || !f1.includes('N<sub>total</sub>')) {
  throw new Error('Failed vertical fraction/subscript on P(c) = N_c / N_total: ' + f1);
}
const f2 = formatLatexCore('cos(u, v) = (u \\cdot v) / (||u|| ||v||)');
if (!f2.includes('math-frac') || !f2.includes('‖u‖')) {
  throw new Error('Failed cosine fraction: ' + f2);
}
const f3 = formatLatexCore('\\hat{c} = \\arg\\max_{c \\in C} P(c) \\prod_{i=1}^{n} P(w_i \\mid c)');
if (!f3.includes('math-op') || !f3.includes('op-bot') || !f3.includes('op-top') || f3.includes('\\hat') || f3.includes('\\mid')) {
  throw new Error('Failed big operator / hat / mid: ' + f3);
}
const r4 = renderRichText('在朴素贝叶斯中 P(c) = N_c / N_total 是类别先验概率。');
if (!r4.includes('math-frac') || !r4.includes('N<sub>total</sub>')) {
  throw new Error('Failed inline prose ASCII formula upgrade: ' + r4);
}
const r5 = renderRichText('• 后验比较时的公共项\nĉ = argmax_c [ P(c) · ∏_i P(w_i | c) ]\n• 工程上常取对数相加 (log P(c) + Σ log P(w_i | c)) 防止浮点下溢。');
if (!r5.includes('math-block') || !r5.includes('arg max') || !r5.includes('op-bot">c<') || !r5.includes('op-bot">i<') || !r5.includes('w<sub>i</sub>') || r5.includes('argmax_c') || r5.includes('∏_i') || r5.includes('w_i')) {
  throw new Error('Failed Unicode/bare-underscore formula upgrade from user screenshot:\n' + r5);
}
const mm = buildMindmapSVG(
  { label: 'Natural Language Processing & Word Embeddings', children: [
    { label: 'Very Long Child Node Title That Must Wrap Cleanly Without Overflowing' },
    { label: 'Second Branch With Sub-children', children: [{ label: 'CBOW Model' }, { label: 'Skip-gram Model' }] }
  ]},
  { label: '自然语言处理与词嵌入', children: [
    { label: '超长中文子节点标题测试自动换行绝不重叠' },
    { label: '第二个分支带子节点', children: [{ label: '连续词袋模型' }, { label: '跳字模型' }] }
  ]},
  'bilingual'
);
if (!mm.includes('<svg') || !mm.includes('自然语言处理')) throw new Error('Mindmap SVG failed');
const fc = buildFlowchartSVG({
  nodes: [
    { id: 'a', label: 'Tokenization & Preprocessing', highlight: true },
    { id: 'b', label: 'TF-IDF Matrix Weighting' },
    { id: 'c', label: 'Cosine Similarity Ranking' },
    { id: 'd', label: 'Evaluation (MAP / NDCG)' }
  ],
  edges: [
    { from: 'a', to: 'b', label: 'tokens' },
    { from: 'b', to: 'c', label: 'vectors' },
    { from: 'a', to: 'c', label: 'skip' },
    { from: 'c', to: 'd', label: 'top-k' }
  ]
}, 'orig');
if (!fc.includes('fill-opacity="0.96"') || !fc.includes('<path d="M')) throw new Error('Flowchart SVG pill/path failed');
console.log('NODE_RUNTIME_MATH_AND_SVG_OK');
"""
    )
    with tempfile.TemporaryDirectory() as tmpdir:
        js_file = Path(tmpdir) / "probe.js"
        js_file.write_text(js_probe, encoding="utf-8")
        proc = subprocess.run(["node", str(js_file)], capture_output=True, text=True, encoding="utf-8")
        assert proc.returncode == 0, f"Node runtime test failed:\n{proc.stdout}\n{proc.stderr}"
    print("[PASS] 6/6 Textbook formula typesetter (P(c)=N_c/N_total, stacked limits) & zero-overlap SVG layout")


def test_code_blocks_subheads_and_print_css() -> None:
    """Verify fenced code blocks, indentation preservation, snake_case safety, subheads, and A4 print CSS."""
    html = (ROOT / "core" / "app_template.html").read_text(encoding="utf-8")
    for token in (
        "@media print",
        'id="printBtn"',
        ".rt-code-wrap",
        ".rt-code-block",
        ".rt-subhead",
        ".answer-body",
        ".answer-explain-box",
    ):
        assert token in html, f"Missing expected core template feature: {token}"
    assert re.search(r"\.point-content\s*\{[^}]*white-space:\s*pre-wrap", html), (
        ".point-content must preserve indentation via white-space: pre-wrap"
    )

    m_math = re.search(r"const LATEX_SYMBOLS[\s\S]*?function renderRichText[\s\S]*?\n      \}", html)
    assert m_math, "Could not extract renderRichText from app_template.html"

    js_probe = (
        "const esc = s => String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\"/g,'&quot;');\n"
        + m_math.group(0) + "\n"
        + r"""
const sample = [
  '【Part 1 · Prolog & Indented Code】',
  '```prolog',
  'extract_even_above([], _, []).',
  'extract_even_above([H|T], Min, [H|R]) :-',
  '    H > Min,',
  '    0 =:= H mod 2,',
  '    extract_even_above(T, Min, R).',
  '```',
  '【Part 2 · Mixed Code Identifiers & Math】',
  'Check max_duration and in_stock flags while keeping P(c) = N_c / N_total rendered as a fraction.'
].join('\n');

const out = renderRichText(sample);
if (!out.includes('<div class="rt-subhead">【Part 1 · Prolog &amp; Indented Code】</div>')) {
  throw new Error('Subhead banner failed:\n' + out);
}
if (!out.includes('rt-code-wrap') || !out.includes('<div class="rt-code-head"><span>PROLOG</span></div>')) {
  throw new Error('Fenced code block wrapper/header failed:\n' + out);
}
if (out.includes('```')) {
  throw new Error('Raw code fence leaked:\n' + out);
}
if (!out.includes('    H &gt; Min,')) {
  throw new Error('Code indentation was not preserved:\n' + out);
}
if (out.includes('extract<sub>') || out.includes('max<sub>') || out.includes('in<sub>') || out.includes('math-fn">max</span><sub>')) {
  throw new Error('snake_case identifier was wrongly converted into math subscript:\n' + out);
}
if (out.includes('<div class="math-block">Check')) {
  throw new Error('English prose line containing inline formula was wrongly converted into display math block:\n' + out);
}
if (!out.includes('math-frac') || !out.includes('N<sub>total</sub>')) {
  throw new Error('Math formula inside mixed text failed to render:\n' + out);
}
console.log('CODE_SUBHEAD_PRINT_OK');
"""
    )
    with tempfile.TemporaryDirectory() as tmpdir:
        js_file = Path(tmpdir) / "probe_code.js"
        js_file.write_text(js_probe, encoding="utf-8")
        proc = subprocess.run(["node", str(js_file)], capture_output=True, text=True, encoding="utf-8")
        assert proc.returncode == 0, f"Node code/subhead regression test failed:\n{proc.stdout}\n{proc.stderr}"
    print("[PASS] 7/7 Fenced code blocks, snake_case safety, 【subhead】 banners & A4 print stylesheet")


def test_analyze_study_feedback_and_tutor_ui() -> None:
    """Verify CLI analyze-feedback, JS btoa UTF-8 sync decoding, false-confidence detection, and Tutor UI syntax."""
    import base64

    blueprint = [
        {"type": "single_choice", "label": "选择题", "count_per_paper": 3, "points_each": 2},
        {"type": "term_definition", "label": "名词解释", "count_per_paper": 2, "points_each": 4},
        {"type": "subjective", "label": "主观题", "count_per_paper": 2, "points_each": 10},
    ]
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        data_file = tmp / "course_data.json"
        bp_file = tmp / "bp.json"
        bp_file.write_text(json.dumps(blueprint, ensure_ascii=False), encoding="utf-8")
        run_cli([
            "init", "--data", str(data_file),
            "--course", "计算机网络",
            "--source-type", "full_plus_outline",
            "--blueprint", str(bp_file),
            "--target-papers", "10",
        ])
        for idx, ch in enumerate(make_sample_chapters()):
            ch_file = tmp / f"ch{idx + 1}.json"
            ch_file.write_text(json.dumps(ch, ensure_ascii=False), encoding="utf-8")
            run_cli(["add-chapter", "--data", str(data_file), "--file", str(ch_file)])

        qs = make_sample_questions(blueprint, target_papers=10)
        q_file = tmp / "qs.json"
        q_file.write_text(json.dumps(qs, ensure_ascii=False), encoding="utf-8")
        run_cli(["add-questions", "--data", str(data_file), "--file", str(q_file)])

        # Simulate realistic browser progress:
        # - ch2-t1-p2 (high priority): selfMastered=True, but got q005 wrong -> false-confidence trap!
        # - ch1-t1-p1 (high priority): selfMastered=True, 2 questions right -> fully mastered (100%)
        # - ch1-t2-p1 (high priority): neither selfMastered nor practiced -> weakest high priority (0%)
        browser_state = {
            "selfMastered": {"ch1-t1-p1": True, "ch2-t1-p2": True},
            "quizStats": {
                "q001": {"attempts": 1, "bestScore": 1, "lastScore": 1},
                "q002": {"attempts": 1, "bestScore": 1, "lastScore": 1},
                "q005": {"attempts": 2, "bestScore": 0, "lastScore": 0},
            },
            "wrongIds": {"q005": True},
            "examRecords": [{"date": "2026/12/27", "score": 52, "total": 100, "durationSec": 900}],
            "weights": {"self": 40, "quiz": 60},
            "savedPaper": {"patternName": "预测逻辑 A · 测试中文编码"},
        }
        sync_code = base64.b64encode(json.dumps(browser_state, ensure_ascii=False).encode("utf-8")).decode("ascii")
        report_block = f"【FinalSolu 期末学习诊断报告】\nSYNC_CODE: {sync_code}\n"

        fb = run_cli(["analyze-feedback", "--data", str(data_file), "--sync-code", report_block])
        assert fb["ok"] is True
        ov = fb["overall_summary"]
        assert ov["course_name"] == "计算机网络"
        assert ov["wrong_question_count"] == 1
        assert ov["fully_mastered_count"] >= 1
        trap_ids = [t["kp_id"] for t in fb["false_confidence_traps"]]
        assert "ch2-t1-p2" in trap_ids, f"Expected ch2-t1-p2 in false_confidence_traps, got {trap_ids}"
        weak_high_ids = [p["kp_id"] for p in fb["weakest_high_priority_points"]]
        weak_other_ids = [p["kp_id"] for p in fb["weakest_other_points"]]
        assert "ch2-t1-p2" in weak_high_ids, f"Expected ch2-t1-p2 in weakest_high_priority_points, got {weak_high_ids}"
        assert "ch1-t1-p1" not in weak_high_ids, "Fully mastered high-priority point should not appear in weakest list"
        assert "ch1-t2-p1" in weak_other_ids, f"Expected ch1-t2-p1 in weakest_other_points, got {weak_other_ids}"
        assert fb["wrong_questions_detail"][0]["id"] == "q005"

    # Also verify compiled demo HTML script syntax via `node --check` and presence of Tutor UI hooks
    demo_html = ROOT / "dist" / "demo_计算机网络_期末复习软件.html"
    html_text = demo_html.read_text(encoding="utf-8")
    for token in ("__askAiPoint", "__askAiQuestion", "__exportDiagnosticForAi", "LEGACY_STORAGE_KEY", "SYNC_CODE:"):
        assert token in html_text, f"Missing Tutor/Storage token in compiled HTML: {token}"
    m_script = re.search(r"<script>([\s\S]*?)</script>\s*</body>", html_text)
    assert m_script, "Could not locate main <script> block in demo HTML"
    with tempfile.TemporaryDirectory() as tmpdir:
        js_path = Path(tmpdir) / "app_runtime.js"
        js_path.write_text(m_script.group(1), encoding="utf-8")
        chk = subprocess.run(["node", "--check", str(js_path)], capture_output=True, text=True, encoding="utf-8")
        assert chk.returncode == 0, f"Compiled app_template.html JS syntax error:\n{chk.stderr}"
    print("[PASS] 8/8 AI study feedback analyzer (CLI + MCP), false-confidence traps & full compiled JS syntax check")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    test_setup_auto_path()
    test_cli_pipeline_and_demo()
    test_mcp_stdio_server()
    test_scan_input_folders()
    test_mcq_longest_answer_bias_audit()
    test_formula_and_svg_runtime()
    test_code_blocks_subheads_and_print_css()
    test_analyze_study_feedback_and_tutor_ui()
    print("\nALL TESTS PASSED SUCCESSFULLY!")
