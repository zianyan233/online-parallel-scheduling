// Independent replay of every offline witness on the saved grouped lists.
// Inputs: machine count, gamma in millionths, phase count, certificate path.
#include <algorithm>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
using Size = __int128_t;
using Class = std::pair<Size, int>;
void require(bool ok, const char *msg) {
    if (!ok)
        throw std::runtime_error(msg);
}
Size size_of(const std::string &s) {
    Size n = 0;
    for (char c : s) {
        require(c >= '0' && c <= '9', "invalid integer");
        n = n * 10 + (c - '0');
        require(n < (Size(1) << 96), "size outside verified arithmetic range");
    }
    require(n > 0, "nonpositive job");
    return n;
}

// Among ascending sizes, find the nearest nonempty index at or below an index.
// Index zero is a sentinel. This structure only supports deletions.
struct Available {
    std::vector<int> prev;
    explicit Available(int n) : prev(n + 1) { std::iota(prev.begin(), prev.end(), 0); }
    int last(int i) {
        while (prev[i] != i) {
            prev[i] = prev[prev[i]];
            i = prev[i];
        }
        return i;
    }
    void erase(int i) { prev[i] = last(i - 1); }
};

int check_packing(const std::map<Size, int> &counts, Size cap, int m) {
    std::vector<Size> size = {0};
    std::vector<int> left = {0};
    Size expected_work = 0, packed_work = 0;
    for (auto [p, n] : counts) {
        size.push_back(p);
        left.push_back(n);
        expected_work += p * n;
    }
    Available available(counts.size());
    int bins = 0;
    std::vector<std::pair<int, int>> pattern;
    while (int top = available.last(int(counts.size()))) {
        Size free = cap;
        int copies = m;
        pattern.clear();
        for (int i = top; i > 0;) {
            if (size[i] > free) {
                auto it = std::upper_bound(size.begin() + 1, size.begin() + i, free);
                i = available.last(int(it - size.begin()) - 1);
                continue;
            }
            int n = int(std::min<Size>(left[i], free / size[i]));
            pattern.emplace_back(i, n);
            copies = std::min(copies, left[i] / n);
            free -= size[i] * n;
            i = available.last(i - 1);
        }
        require(!pattern.empty() && copies > 0, "empty bin pattern");
        Size load = 0;
        for (auto [i, n] : pattern) {
            int used = copies * n;
            require(n > 0 && used <= left[i], "unavailable copies");
            left[i] -= used;
            if (!left[i])
                available.erase(i);
            load += n * size[i];
        }
        require(load <= cap, "overfull bin");
        bins += copies;
        require(bins <= m, "too many bins");
        packed_work += copies * load;
    }
    require(packed_work == expected_work, "incomplete packing");
    return bins;
}

int main(int argc, char **argv) {
    require(argc == 5, "usage: verify_large m gamma_millionths phases rows.txt");
    const int m = std::stoi(argv[1]), gamma = std::stoi(argv[2]), phases = std::stoi(argv[3]);
    require(m >= 2 && m <= 1000000 && gamma > 0 && gamma < 1000000 && phases >= 1 && phases <= 40,
            "invalid parameters");
    std::ifstream in(argv[4]);
    require(in.is_open(), "missing certificate");
    std::vector<std::vector<Class>> rows(phases + 2);
    int i, n, last = 1;
    std::string term;
    while (in >> i) {
        require(bool(in >> term >> n), "truncated row");
        require(i >= 1 && i <= phases + 1 && (i == last || i == last + 1) && n > 0 && n <= m,
                "invalid row");
        Size p = size_of(term);
        require(rows[i].empty() || p > rows[i].back().first, "unordered phase");
        rows[i].emplace_back(p, n);
        last = i;
    }
    require(in.eof() && rows.back().size() == 1 && rows.back()[0].second == 1,
            "missing or malformed final job");
    std::map<Size, int> jobs;
    Size sum = 0;
    int checked = 0, maxbins = 0;
    for (i = 1; i <= phases; ++i) {
        require(!rows[i].empty(), "missing phase");
        sum += rows[i][0].first;
        int num = 0;
        for (auto [p, k] : rows[i]) {
            require(k <= m - num, "too many jobs in phase");
            num += k;
            jobs[p] += k;
            const Size cap = (sum + p) * 1000000 / (1000000 + gamma);
            maxbins = std::max(maxbins, check_packing(jobs, cap, m));
            ++checked;
        }
        require(num == m, "incomplete phase");
    }
    const Size f = rows.back()[0].first;
    jobs[f] += 1;
    const int endbins = check_packing(jobs, f, m);
    require(1000000 * sum >= gamma * f, "terminal inequality fails");
    std::cout << "m=" << m << " phases=" << phases << " jobs=" << (phases * m + 1)
              << " verified_class_prefixes=" << checked << " max_prefix_bins=" << maxbins
              << " terminal_bins=" << endbins << " ratio=" << (1000000 + gamma) << "/1000000\n";
}
