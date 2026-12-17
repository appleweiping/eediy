# Stanford CS 144：计算机网络导论与 C++20 TCP/IP 协议栈构建

> - **开课院校 / 授课教师**：Stanford University（Keith Winstein, Nick McKeown & Philip Levis）
> - **先修要求**：现代 C++ 编程基础（RAII、STL 容器与无裸指针内存安全）、计算机系统与套接字基础（[CMU 15-213](../hw-sw-codesign/cmu-15213-csapp.md) 加分）
> - **实验与仿真工具栈**：Ubuntu Linux / WSL2, `g++-12+` / `clang++` (**C++20**), `CMake`, `CTest`, `Wireshark` / `tcpdump`, Linux `TUN/TAP` 虚拟网卡
> - **课程难度**：🌟🌟🌟🌟
> - **预计学时**：70–95 小时（精炼短视频讲义 + Checkpoints 0–7 从零手写完整 TCP 状态机、ARP 与 IP 路由器并通过全套严苛单元测试）

## 课程定位：不调系统 Socket 黑盒，用现代 C++20 亲手造出能与真实互联网通话的 TCP/IP 协议栈

很多工科生学完《计算机网络》，能背出 OSI 七层模型名词和三次握手四次挥手箭头图，但只要追问三个真实的边界状态问题，立刻就会被问住：

- 当接收窗口只剩 `0` 字节（`rwnd == 0`）导致发送方暂停发包后，如果接收方稍后腾出了缓冲区并发送的窗口更新纯 `ACK` 包在无线链路上**丢了**，双方会不会永远死锁互等？（答案：**零窗口探测 Zero-Window Probing**！）
- 32 位 TCP 序号空间只有 $2^{32} \approx 4.29\text{ GB}$，在 $10\text{ Gbps}$ 高速网卡上不到 4 秒就会回绕归零；如何把循环回绕的 32 位报文序号无歧义地映射回单调递增的 64 位流绝对索引？
- 如果后发的 `seq = 200..300` 数据段比先发的 `seq = 100..250`（含部分重叠重传字节！）先到达网卡，接收端如何在严格遵守内存上限（防恶意耗尽内存 DoS 攻击）的前提下完成零拷贝或常数开销区间合并？

由斯坦福网络系统学者 **Keith Winstein**（Mosh 移动 Shell 作者）与 **Nick McKeown**（SDN 软件定义网络与 OpenFlow 先驱）共同设计的 **Stanford CS 144**，是全球把“在代码中彻底证伪一切模糊理解”贯彻得最彻底的网络工程课。在整个学期的 **Minnow**（早期版本代号 **Sponge**）系列渐进式实验中，你不能调用操作系统现成的 TCP 实现，而是**基于现代 C++20 从零写出一整套用户态网络协议栈**：从内存受限字节流管道、乱序区间重组器、32 位序号回绕器、带指数退避定时器的 TCP 收发滑动窗口状态机，一直写到 **ARP 以太网地址解析**与**最长前缀匹配 IP 路由器**——最终挂载到 Linux `TUN/TAP` 虚拟网络接口上，用你自己写的 TCP 协议栈直接向真实的斯坦福 Web 服务器发起 HTTP 请求并成功下载网页！

## Minnow / Sponge 协议栈八级通关实验架构

| 实验检查点 (Checkpoint) | 核心手写 C++20 组件 | 攻克的网络协议状态与极端边界测试 |
| :--- | :--- | :--- |
| **CP 0 · 热身与内存安全流** | `webget` & 内存受限 `ByteStream` | 体验真实 HTTP 报文交互；在不允许任何 `malloc/new` 裸指针的前提下实现严格遵守 `capacity` 水位的流控双端队列 |
| **CP 1 · 乱序字节流重组器** | `Reassembler`（区间合并引擎） | 处理任意乱序到达、互相重叠、重复重传、超出可用容量窗口截断以及带 `EOF` 结束标志的碎片子串合并 |
| **CP 2 · TCP 接收端与序号回绕** | `Wrap32` & `TCPReceiver` | 实现 32 位循环序号（含 `SYN` 与 `FIN` 各占一个虚拟序号！）与 64 位绝对流索引之间的最近邻双向无损转换，生成累积确认 `ackno` 与接收窗口 `window_size` |
| **CP 3 · TCP 发送端与超时重传** | `TCPSender`（ARQ 滑动窗口） | 维护未确认在途字节（`bytes_in_flight`）、单一最早未确认段重传定时器（RTO 指数翻倍退避）、**零窗口 1 字节探测**及 `SYN`/`FIN` 捎带边界 |
| **CP 4 · 全双工 TCP 对等连接** | `TCPConnection` / 真实 `TUN` 联调 | 拼装收发两端状态机，处理 `RST` 异常复位与 `TIME_WAIT` 优雅关闭（Lingering），通过虚拟网卡与 Linux 内核原生 TCP 跑通大文件互传！ |
| **CP 5 & 6 · 数据链路与 IP 路由** | `NetworkInterface` (ARP) & `Router` | 实现带 30 秒过期缓存与防 ARP 洪泛限流的以太网帧封装器，以及支持 `0.0.0.0/0` 默认路由的 32 位最长前缀匹配（Longest-Prefix Match）IPv4 转发器 |
| **CP 7 · 端到端全栈联调与拥塞控制** | 全栈网络拓扑 + AIMD 拥塞控制 | 将你写的 TCP、ARP 与 IP 路由器串联进虚拟多跳拓扑，分析高带宽时延积（BDP）与丢包下的吞吐量与排队时延 |

## 手写 TCP 状态机与链路层三大高频踩坑指南

!!! warning "写 CS 144 C++20 协议栈最常在 Autograder 挂掉的三处隐蔽陷阱"
    1. **忘记 `SYN` 和 `FIN` 控制标志在 TCP 序号空间里各自真实占用 1 个序号（`sequence_length()`）**：初学者经常只算 `payload.size()`！实际上，`SYN` 占据绝对序号 `0`，第一个真实应用数据字节的绝对序号是 `1`（对应流索引 `stream_index = 0`）；`FIN` 同样占据末尾 1 个序号，因此即使 `payload` 为空，一个同时携带 `SYN + FIN` 的段总序号长度也是 `2`，且**发送 `FIN` 本身也必须消耗发送窗口额度**——若剩余可用窗口只够塞下最后几个数据字节而塞不下 `FIN` 的那 1 个序号，`FIN` 必须留到下一包再发！
    2. **把零窗口探测（Zero-Window Probe）和正常拥塞超时混为一谈**：当对端通告 `window_size == 0` 时，`TCPSender` 必须假装对端窗口大小等于 `1` 试探性地发出一包 1 字节（或 `SYN`/`FIN`）探测段以诱发对端回传最新 `ACK`；最微妙的 RFC 规范细节是：**当对端报告窗口确实为 0 时，若该探测包超时重传，重传定时器 RTO 不应执行指数翻倍退避（Exponential Backoff），也不累加连续重传超时断开计数**，因为这是对端应用层暂未读走数据的正常流控，而非网络链路拥塞崩溃！
    3. **ARP 未命中时直接覆盖或丢弃待发 IP 数据报，或每秒狂发重复 ARP 广播**：在 `NetworkInterface` 中，如果下一跳 IP 的 MAC 地址尚不在缓存表里，可能有连续 5 个属于同一 TCP 窗口的数据报紧接着到达——你必须用队列把这 5 个待发数据报**全部暂存**起来等 `ARP Reply` 回来一并发出，同时对同一个目标 IP **5 秒内严禁重复广播第二条 `ARP Request`** 以免引发局域网广播风暴。

## C++20 核心机制精粹：`Wrap32` 序号解回绕与 `Reassembler` 区间剪裁合并

下面这段零外部依赖、符合现代 **C++20** 标准的自包含验证程序（直接用 `g++ -std=c++20` 编译即可运行并通过全部 `assert`），浓缩展示了 CS 144 Checkpoints 1–2 最考验位运算与边界思维的两大核心算法：**64 位最近邻 `unwrap` 序号解回绕**与**内存上限严格受控的乱序重叠区间合并器**：

```cpp
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>

// 1. CS 144 Checkpoint 2 核心: 将 32 位循环 TCP 序号还原为距离 checkpoint 最近的 64 位绝对序号
uint64_t unwrap_seqno(uint32_t raw_32, uint32_t isn, uint64_t checkpoint) {
    constexpr uint64_t TWO32 = 1ULL << 32;
    const uint64_t offset = static_cast<uint64_t>(raw_32 - isn);  // uint32 无符号减法天然模 2^32
    if (checkpoint <= offset) return offset;
    const uint64_t wraps = (checkpoint - offset + (TWO32 >> 1)) >> 32;
    return offset + wraps * TWO32;
}

// 2. CS 144 Checkpoint 1 核心: 严格受容量窗口 [first_unassembled, first_unacceptable) 约束的乱序区间合并器
class MiniReassembler {
    uint64_t next_idx_ = 0;
    uint64_t cap_;
    std::string delivered_;
    std::map<uint64_t, std::string> buf_;  // 维护互不重叠、互不相邻的有序乱序片段

public:
    explicit MiniReassembler(uint64_t capacity) : cap_(capacity) {}

    void insert(uint64_t first_index, std::string data) {
        const uint64_t win_end = next_idx_ + cap_;
        const uint64_t seg_start = std::max(first_index, next_idx_);
        const uint64_t seg_end = std::min(first_index + data.size(), win_end);
        if (seg_start >= seg_end) return;  // 完全已交付或超出接收容量窗口，安全丢弃防内存溢出

        std::string slice = data.substr(seg_start - first_index, seg_end - seg_start);
        uint64_t merged_l = seg_start, merged_r = seg_end;

        // 合并所有与 [merged_l, merged_r] 存在交集或首尾紧邻的已缓存乱序区间
        auto it = buf_.lower_bound(merged_l);
        if (it != buf_.begin() && std::prev(it)->first + std::prev(it)->second.size() >= merged_l) --it;
        while (it != buf_.end() && it->first <= merged_r) {
            const uint64_t ex_l = it->first, ex_r = ex_l + it->second.size();
            if (ex_l < merged_l) {
                slice = it->second.substr(0, merged_l - ex_l) + slice;
                merged_l = ex_l;
            }
            if (ex_r > merged_r) {
                slice += it->second.substr(merged_r - ex_l);
                merged_r = ex_r;
            }
            it = buf_.erase(it);
        }
        buf_.emplace(merged_l, std::move(slice));

        // 一旦头部空洞补齐 (merged_l == next_idx_)，立即按序推入字节流并推进滑动窗口前沿
        if (!buf_.empty() && buf_.begin()->first == next_idx_) {
            delivered_ += buf_.begin()->second;
            next_idx_ += buf_.begin()->second.size();
            buf_.erase(buf_.begin());
        }
    }
    const std::string& output() const { return delivered_; }
};

int main() {
    // 验证跨越 4GB (2^32) 边界的 TCP 序号无损解回绕
    assert(unwrap_seqno(15U, 10U, (1ULL << 32) * 3 + 2) == (1ULL << 32) * 3 + 5);

    // 验证乱序、部分重叠与容量裁剪下的精确重组
    MiniReassembler r(16);
    r.insert(4, "efgh");          // 乱序先到，暂存
    r.insert(2, "cdef");          // 与 [4,8) 部分重叠 -> 自动合并为 [2,8): "cdefgh"
    r.insert(0, "abcd");          // 补齐头部空洞 [0,4) -> 一次性按序交付 "abcdefgh"!
    assert(r.output() == "abcdefgh");
    std::cout << "Wrap32 & Reassembler Verified -> Delivered stream: " << r.output() << "\n";
    return 0;
}
```

## 自学刷课与测试通关策略

1. **理论视频搭配《Computer Networking: A Top-Down Approach》对照看**：CS 144 的教学视频由 Nick McKeown 与 Philip Levis 录制，每段仅 8–15 分钟，重点讲透分组交换排队延迟、端到端设计原则（End-to-End Principle）、缓冲膨胀（Bufferbloat）与公平队列算法；遇到路由协议（BGP / OSPF）背景细节时，可随时查阅 Kurose & Ross 经典教材对应小节。
2. **用 `ctest --output-on-failure` 驱动每一行状态机设计**：斯坦福官方 `Minnow` 仓库内置了一套覆盖上百种刁钻网络乱序和丢包场景的本地自动化测试套件（包含吞吐量性能基准 `tcp_benchmark`——写得烂的 `std::string` 反复头部拷贝会把吞吐量卡在几十 MB/s，而采用 `std::string_view` 或引用计数分块缓冲优化后在单核上能轻松飙过 **3–8 Gbps**！）。
3. **养成现代 C++20 工程洁癖**：官方脚手架默认开启极严苛的 `-Wall -Wextra -Werror` 与 `AddressSanitizer / UndefinedBehaviorSanitizer`。跟随实验指南彻底告别裸指针、全局变量和手写析构函数，练出工业级零内存泄漏系统级 C++ 编码功底。

## 精选教材与开源参考资源

- **Stanford CS 144 官方课程主页（最新 `Minnow` 实验讲义与日程）**：[Stanford CS 144: Introduction to Computer Networking (`cs144.github.io`)](https://cs144.github.io/)
- **官方最新 C++20 实验脚手架仓库**：[CS144/minnow — Stanford CS 144 Lab Starter Code](https://github.com/CS144/minnow)
- **已验证完整通关参考实现与学习笔记仓库**：
    - Stanford CS 144 全套 TCP/IP 协议栈（ByteStream / Reassembler / TCP Receiver & Sender / ARP / Router）参考实现与排障记录：[appleweiping/cs144-tcp](https://github.com/appleweiping/cs144-tcp)
- **权威配套教材与协议规范**：
    - James F. Kurose & Keith W. Ross, *Computer Networking: A Top-Down Approach* (8th Edition, Pearson)——全网可读性极佳的计算机网络体系教材。
    - [RFC 9293 — Transmission Control Protocol (TCP)](https://datatracker.ietf.org/doc/html/rfc9293)（整合更新了经典 RFC 793 的现代 IETF TCP 正式规范——写 `TCPSender` 与 `TCPReceiver` 边界条件时的终极裁判标准）。
