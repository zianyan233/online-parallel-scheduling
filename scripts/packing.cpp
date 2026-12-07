// Exact integer P_m || C_max by capacity bisection and descending-job DFS.
#include <algorithm>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>
using Integer = long long;
struct Solver {
    int m;
    std::vector<Integer> jobs, loads;
    Integer cap;
    std::vector<int> assignment;
    bool feasible(int depth) {
        if (depth == int(jobs.size()))
            return true;
        const Integer item = jobs[depth];
        std::vector<Integer> tried;
        for (int i = 0; i < m; ++i) {
            const Integer old = loads[i];
            if (old + item > cap || std::find(tried.begin(), tried.end(), old) != tried.end())
                continue;
            tried.push_back(old);
            loads[i] += item;
            assignment[depth] = i;
            if (feasible(depth + 1))
                return true;
            loads[i] = old;
            // All unopened bins are interchangeable. Bins are opened in index order.
            if (!old)
                break;
            // If this job fills the bin exactly, any other feasible completion
            // can move the contents filling that residual space to its old bin.
            if (old + item == cap)
                break;
        }
        return false;
    }
    Integer opt() {
        std::sort(jobs.rbegin(), jobs.rend());
        loads.assign(m, 0);
        assignment.resize(jobs.size());
        for (Integer j : jobs)
            *std::min_element(loads.begin(), loads.end()) += j;
        Integer hi = *std::max_element(loads.begin(), loads.end());
        Integer lo =
            std::max(jobs[0], (std::accumulate(jobs.begin(), jobs.end(), 0LL) + m - 1) / m);
        for (int k = 1; k * m < int(jobs.size()); ++k) {
            Integer pile = std::accumulate(jobs.begin() + k * m - k, jobs.begin() + k * m + 1, 0LL);
            lo = std::max(lo, pile);
        }
        while (lo < hi) {
            cap = lo + (hi - lo) / 2;
            std::fill(loads.begin(), loads.end(), 0);
            if (feasible(0))
                hi = *std::max_element(loads.begin(), loads.end());
            else
                lo = cap + 1;
        }
        return lo;
    }
};
int main(int argc, char **argv) {
    int m, n;
    while (std::cin >> m >> n) {
        Solver s;
        if (m < 2 || n < 1)
            return 1;
        s.m = m;
        s.jobs.resize(n);
        for (auto &j : s.jobs)
            if (!(std::cin >> j) || j <= 0)
                return 1;
        const Integer optimal = s.opt();
        std::cout << optimal;
        if (argc == 2 && std::string(argv[1]) == "--witness") {
            s.cap = optimal;
            s.loads.assign(m, 0);
            if (!s.feasible(0))
                return 2;
            for (int bin : s.assignment)
                std::cout << ' ' << bin;
        }
        std::cout << std::endl;
    }
}
