# Stanford CS 144: Introduction to Computer Networking & C++20 TCP/IP Stack

> - **Institution & Instructors**: Stanford University (Keith Winstein, Nick McKeown & Philip Levis)
> - **Prerequisites**: Modern C++ Fundamentals (RAII, STL containers, zero raw-pointer memory safety), Computer Systems basics ([CMU 15-213](../hw-sw-codesign/cmu-15213-csapp.md) recommended)
> - **Lab & Simulation Stack**: Ubuntu Linux / WSL2, `g++-12+` / `clang++` (**C++20**), `CMake`, `CTest`, `Wireshark` / `tcpdump`, Linux `TUN/TAP` virtual network devices
> - **Difficulty**: 🌟🌟🌟🌟
> - **Estimated Workload**: 70–95 hours (concise lecture videos + Checkpoints 0–7 implementing a complete TCP state machine, ARP resolver, and IPv4 router passing full automated regression suites)

## Course Positioning: Building a Live, RFC-Compliant C++20 TCP/IP Network Stack From Scratch

Many students finish an undergraduate networking lecture able to recite the seven OSI layers and sketch a three-way handshake diagram, yet stall immediately when confronted with real protocol state-machine edge cases:

- Suppose a receiver advertises `window_size == 0` (`rwnd == 0`), pausing the sender, and later frees buffer space—but the receiver's standalone window-update `ACK` packet **drops** on a noisy Wi-Fi link. Why don't both endpoints deadlock forever? *(Answer: **Zero-Window Probing**!)*
- TCP's 32-bit sequence-number header wraps every $2^{32} \approx 4.29\text{ GB}$—under 4 seconds on a $10\text{ Gbps}$ link. How do you map wrapping 32-bit wire sequence numbers unambiguously onto monotonic 64-bit stream indices?
- When out-of-order segment `seq = 200..300` arrives ahead of partially overlapping segment `seq = 100..250`, how do you coalesce intervals under a strict memory ceiling (preventing memory-exhaustion DoS attacks) at multi-gigabit single-core throughput?

Designed at Stanford by **Keith Winstein** (creator of Mosh) and **Nick McKeown** (pioneer of SDN and OpenFlow), **Stanford CS 144** replaces passive textbook reading with one unifying engineering project (**`Minnow`**, formerly **`Sponge`**). Without calling the OS kernel's TCP socket stack, you write **an entire user-space network stack in clean modern C++20**: a flow-controlled byte stream, an out-of-order interval reassembler, 32-bit sequence-number unwrapping, a sliding-window ARQ `TCPReceiver` and `TCPSender` with exponential-backoff retransmission timers, an **Ethernet ARP resolver**, and a **longest-prefix-match IPv4 router**—ultimately attaching your code to a Linux `TUN/TAP` virtual interface to fetch real web pages over the live internet!

## The `Minnow` / `Sponge` Eight-Checkpoint Architecture

| Lab Checkpoint | Hand-Built C++20 Component | Protocol Edge Cases & Stress Tests Mastered |
| :--- | :--- | :--- |
| **CP 0 · Warmup & Safe Pipes** | `webget` & bounded `ByteStream` | Raw HTTP over sockets; zero-pointer RAII flow-controlled byte buffer enforcing strict `capacity` watermarks |
| **CP 1 · Stream Reassembler** | `Reassembler` (interval coalescer) | Arbitrary out-of-order arrival, partial overlaps, duplicate retransmissions, capacity clipping, and `EOF` byte tracking |
| **CP 2 · TCP Receiver & Wrap32** | `Wrap32` & `TCPReceiver` | Bidirectional mapping between 32-bit modular wire sequence numbers (`SYN` and `FIN` each occupy 1 sequence number!) and 64-bit absolute indices; cumulative `ackno` & `window_size` |
| **CP 3 · TCP Sender & ARQ Timer** | `TCPSender` (sliding-window ARQ) | Tracking `bytes_in_flight`, single oldest-unacknowledged RTO timer with exponential backoff, **1-byte zero-window probing**, and piggybacked `SYN`/`FIN` window bounds |
| **CP 4 · Full-Duplex Peer TCP** | `TCPConnection` / live `TUN` bench | Integrating RX + TX state machines, `RST` abort handling, `TIME_WAIT` lingering, and exchanging multi-megabyte files at gigabit speeds against Linux's native kernel TCP |
| **CP 5 & 6 · Link ARP & IP Router** | `NetworkInterface` (ARP) & `Router` | 30-second expiring ARP table with pending-datagram queues and 5-second ARP broadcast throttling; 32-bit **Longest-Prefix-Match** IPv4 forwarding (`0.0.0.0/0` default route & TTL decrement) |
| **CP 7 · End-to-End Topology** | Full-stack multi-hop router + TCP | Connecting your `TCPSender`/`TCPReceiver`, `NetworkInterface`, and `Router` across simulated lossy bottleneck links |

## Three Subtle Protocol Bugs Caught by the CS 144 Autograder

!!! warning "Three Classic Edge-Case Traps When Implementing `Minnow` in C++20"
    1. **Forgetting that `SYN` and `FIN` each consume 1 sequence number (`sequence_length()`)**: `SYN` occupies absolute sequence index `0`, so the first payload byte sits at absolute sequence `1` (`stream_index = 0`). Likewise, `FIN` occupies 1 virtual byte at the end of the stream—meaning an empty `SYN + FIN` segment has `sequence_length() == 2`, and **transmitting `FIN` itself requires 1 byte of available receiver window**! If the remaining window only fits your last payload bytes without room for `FIN`, you *must* hold `FIN` back for a subsequent segment.
    2. **Applying exponential RTO backoff during Zero-Window Probing**: When the peer reports `window_size == 0`, `TCPSender` treats the effective window as `1` and sends a 1-byte probe so the peer is forced to reply with an updated `ACK` once its application drains the receive buffer. Crucially, **if a zero-window probe times out while the peer's advertised window is genuinely zero, you must NOT double the RTO (no exponential backoff)!** A zero window reflects normal receiver flow control, not network congestion collapse.
    3. **Dropping queued IP datagrams or flooding duplicate `ARP Request` broadcasts on a cache miss**: When five packets burst toward an uncached next-hop IPv4 address within a millisecond, `NetworkInterface` must enqueue *all five* datagrams and flush them once the `ARP Reply` arrives—while suppressing any duplicate `ARP Request` for that same target IP for at least `5,000 ms` to avoid broadcast storms.

## Modern C++20 Verification: 64-Bit `Wrap32` Unwrapping & Capacity-Clipped Interval Reassembly

Compile and run this standalone, zero-dependency **C++20** testbench (`g++ -std=c++20 -O2`) to verify the two foundational algorithms at the heart of Checkpoints 1 and 2—**nearest-checkpoint 32-to-64-bit sequence unwrapping** across $4\text{ GB}$ boundaries and **strictly memory-bounded overlapping interval reassembly**:

```cpp
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>

// 1. CS 144 Checkpoint 2 Core: Unwrap 32-bit modular TCP sequence number closest to 64-bit checkpoint
uint64_t unwrap_seqno(uint32_t raw_32, uint32_t isn, uint64_t checkpoint) {
    constexpr uint64_t TWO32 = 1ULL << 32;
    const uint64_t offset = static_cast<uint64_t>(raw_32 - isn);  // Unsigned uint32 subtraction wraps mod 2^32
    if (checkpoint <= offset) return offset;
    const uint64_t wraps = (checkpoint - offset + (TWO32 >> 1)) >> 32;
    return offset + wraps * TWO32;
}

// 2. CS 144 Checkpoint 1 Core: Capacity-bounded out-of-order overlapping substring coalescer
class MiniReassembler {
    uint64_t next_idx_ = 0;
    uint64_t cap_;
    std::string delivered_;
    std::map<uint64_t, std::string> buf_;  // Disjoint, non-adjacent out-of-order intervals

public:
    explicit MiniReassembler(uint64_t capacity) : cap_(capacity) {}

    void insert(uint64_t first_index, std::string data) {
        const uint64_t win_end = next_idx_ + cap_;
        const uint64_t seg_l = std::max(first_index, next_idx_);
        const uint64_t seg_r = std::min(first_index + data.size(), win_end);
        if (seg_l >= seg_r) return;  // Already delivered or strictly beyond acceptable capacity window

        std::string slice = data.substr(seg_l - first_index, seg_r - seg_l);
        uint64_t merged_l = seg_l, merged_r = seg_r;

        // Coalesce all cached intervals overlapping or abutting [merged_l, merged_r]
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

        // Flush contiguous prefix immediately once the head hole at next_idx_ closes
        if (!buf_.empty() && buf_.begin()->first == next_idx_) {
            delivered_ += buf_.begin()->second;
            next_idx_ += buf_.begin()->second.size();
            buf_.erase(buf_.begin());
        }
    }
    const std::string& output() const { return delivered_; }
};

int main() {
    // Verify 32-bit sequence unwrapping across three 4-GiB (2^32) wraparounds
    assert(unwrap_seqno(15U, 10U, (1ULL << 32) * 3 + 2) == (1ULL << 32) * 3 + 5);

    // Verify out-of-order arrival + partial overlap coalescing + contiguous flush
    MiniReassembler r(16);
    r.insert(4, "efgh");          // Out-of-order segment buffered
    r.insert(2, "cdef");          // Partially overlaps [4,8) -> coalesced to [2,8): "cdefgh"
    r.insert(0, "abcd");          // Fills head gap [0,4) -> flushes full "abcdefgh" in order!
    assert(r.output() == "abcdefgh");
    std::cout << "Wrap32 & Reassembler Verified -> Delivered stream: " << r.output() << "\n";
    return 0;
}
```

## Self-Study Execution & Throughput Optimization Strategy

1. **Pair Short Concept Videos with Kurose & Ross**: CS 144's concise lecture videos by Nick McKeown and Philip Levis focus sharply on packet-switching queueing theory, the End-to-End Principle, bufferbloat, and congestion control (AIMD, Cubic, BBR). Use Kurose & Ross (*Computer Networking: A Top-Down Approach*) whenever you want broader background on DNS, BGP, or TLS.
2. **Drive Development via `ctest` and `tcp_benchmark`**: Stanford's `Minnow` repository ships with dozens of deterministic unit tests and a single-core throughput benchmark. Naive `std::string::erase(0, n)` front-popping inside `ByteStream` will bottleneck your stack below $100\text{ Mbps}$; switching to a `std::deque<std::string>` chunk queue with front view-offset tracking effortlessly pushes single-core user-space TCP throughput past **$4\text{–}8\text{ Gbps}$**!
3. **Embrace Strict Sanitizer Discipline**: Keep `-Wall -Wextra -Werror` and `AddressSanitizer` / `UndefinedBehaviorSanitizer` enabled across every checkpoint—finishing CS 144 cleanly sharpens your modern systems C++20 craftsmanship dramatically.

## Curated Textbooks & Reference Repositories

- **Official Stanford CS 144 Course Portal**: [Stanford CS 144: Introduction to Computer Networking (`cs144.github.io`)](https://cs144.github.io/)
- **Official Modern C++20 Lab Starter Repository**: [CS144/minnow — Stanford CS 144 Lab Handouts & Test Harness](https://github.com/CS144/minnow)
- **Verified Full-Stack Reference Implementation & Notes**:
    - Complete Stanford CS 144 C++ TCP/IP stack (`ByteStream`, `Reassembler`, `TCPReceiver`/`TCPSender`, `NetworkInterface` ARP, & `Router`) reference & debugging notes: [appleweiping/cs144-tcp](https://github.com/appleweiping/cs144-tcp)
- **Recommended Textbook & Protocol Standard**:
    - James F. Kurose & Keith W. Ross, *Computer Networking: A Top-Down Approach* (8th Edition, Pearson)
    - [RFC 9293 — Transmission Control Protocol (TCP)](https://datatracker.ietf.org/doc/html/rfc9293) (the consolidated modern IETF specification superseding RFC 793—the ultimate arbiter for every `SYN`/`FIN`/`RST` state transition).
