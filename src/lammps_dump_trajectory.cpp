#include "opp/lammps_dump_trajectory.hpp"
#include "opp/lammps_dump_reader.hpp"
#include <fstream>
#include <stdexcept>
#include <string>
#include <utility>
namespace opp {
LammpsDumpTrajectory::LammpsDumpTrajectory(std::filesystem::path path) : path_(std::move(path)) {
    std::ifstream input(path_, std::ios::binary);
    if (!input) throw std::runtime_error("Cannot open LAMMPS trajectory: " + path_.string());
    std::string line;
    while (true) {
        const auto position = input.tellg();
        if (!std::getline(input, line)) break;
        if (line.rfind("ITEM: TIMESTEP", 0) == 0) {
            if (position < 0) throw std::runtime_error("Invalid frame offset while indexing trajectory");
            offsets_.push_back(static_cast<std::streamoff>(position));
        }
    }
    if (offsets_.empty()) throw std::runtime_error("No LAMMPS frames found in: " + path_.string());
}
FrameData LammpsDumpTrajectory::read_frame(std::size_t index) const {
    if (index >= offsets_.size()) throw std::out_of_range("LAMMPS frame index is out of range");
    std::ifstream input(path_, std::ios::binary);
    if (!input) throw std::runtime_error("Cannot reopen LAMMPS trajectory: " + path_.string());
    input.seekg(offsets_[index]);
    if (!input) throw std::runtime_error("Failed to seek to requested LAMMPS frame");
    return LammpsDumpReader::read_frame(input);
}
}
