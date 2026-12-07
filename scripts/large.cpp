// Xiao--Tan phase search on an integer grid; packing oracle uses batched FFD.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <stdexcept>
#include <vector>
using Int = __int128_t;
using Wide = __int128_t;
using Group = std::pair<Int, int>;
const Int SCALE = 100000, DEN = 1000000;
int bins_used(const std::vector<Group> &items, Int capacity, int m) {
    // One pass per distinct bin pattern. Within a bin, take the largest
    // remaining size that fits, including as many copies as will fit.
    std::map<Int, int> left;
    for (auto [p, n] : items)
        left[p] += n;
    int used = 0;
    while (!left.empty() && used <= m) {
        Int space = capacity;
        std::vector<Group> pattern;
        int batch = m + 1;
        for (auto it = left.end(); it != left.begin() && space > 0;) {
            --it;
            if (it->first > space) {
                it = left.upper_bound(space);
                continue;
            }
            int take = int(std::min<Int>(it->second, space / it->first));
            pattern.emplace_back(it->first, take);
            batch = std::min(batch, it->second / take);
            space -= take * it->first;
        }
        if (pattern.empty())
            return m + 1;
        used += batch;
        for (auto [p, n] : pattern) {
            auto it = left.find(p);
            it->second -= batch * n;
            if (!it->second)
                left.erase(it);
        }
    }
    return used;
}

Int narrow(Wide n) {
    if (n < 0 || n > (Int(1) << 96))
        throw std::overflow_error("job size");
    return Int(n);
}

std::string decimal(Int n) {
    std::string result;
    do {
        result.push_back(char('0' + n % 10));
        n /= 10;
    } while (n);
    std::reverse(result.begin(), result.end());
    return result;
}

int main(int argc, char **argv) {
    if (argc != 6)
        return 1;
    const int m = std::stoi(argv[1]), q = std::stoi(argv[2]), phases = std::stoi(argv[4]);
    const Int gamma = std::stoll(argv[3]);
    if (m < 2 || m > 1000000 || q < 1 || phases < 2 || phases > 40 || gamma <= DEN / 2 ||
        gamma >= DEN)
        return 1;
    std::ofstream out(argv[5]);
    out.exceptions(std::ios::badbit | std::ios::failbit);
    Int sum = 0, prev_r = 0;
    std::vector<Group> jobs;
    for (int i = 1; i <= phases; ++i) {
        Int r = SCALE;
        if (i == phases)
            r = narrow(Wide(sum) * DEN / (2 * gamma - DEN));
        else if (i > 1)
            r = narrow((2 * Wide(gamma) * prev_r - Wide(DEN) * sum + DEN - gamma - 1) /
                       (DEN - gamma));
        if (r <= prev_r)
            return 2;
        sum = narrow(Wide(sum) + r);
        const Int upper = narrow(Wide(sum) * DEN / gamma);
        int left = m;
        for (int j = 0; j <= q && left; ++j) {
            const Int p = r + narrow(Wide(upper - r) * j / q);
            const Int capacity = narrow((Wide(sum) + p) * DEN / (DEN + gamma));
            jobs.emplace_back(p, 0);
            auto fits = [&](int n) {
                jobs.back().second = n;
                return bins_used(jobs, capacity, m) <= m;
            };
            int lo = 0, hi = 1;
            while (hi <= left && fits(hi)) {
                lo = hi;
                if (lo == left)
                    break;
                hi = std::min(left, hi * 2);
            }
            while (hi - lo > 1) {
                int mid = lo + (hi - lo) / 2;
                if (fits(mid))
                    lo = mid;
                else
                    hi = mid;
            }
            if (lo) {
                jobs.back().second = lo;
                left -= lo;
                out << i << ' ' << decimal(p) << ' ' << lo << '\n';
            } else
                jobs.pop_back();
        }
        std::cout << "phase " << i << " unfilled " << left << " types " << jobs.size() << std::endl;
        if (left)
            return 2;
        if (i == phases) {
            jobs.emplace_back(upper, 1);
            const int bins = bins_used(jobs, upper, m);
            std::cout << "terminal packing " << bins << " of " << m << std::endl;
            if (bins > m)
                return 2;
            out << phases + 1 << ' ' << decimal(upper) << " 1\n";
        }
        prev_r = r;
    }
}
