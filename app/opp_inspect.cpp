#include "opp/lammps_dump_reader.hpp"
#include "opp/lammps_dump_trajectory.hpp"
#include "opp/xyz_reader.hpp"
#include <fstream>
#include <iostream>
#include <string>
#include <stdexcept>
int main(int argc, char** argv) {
    if (argc < 3 || argc > 4) {
        std::cerr << "Usage: opp-inspect <xyz|lammps> <file> [frame-index]\n";
        return 2;
    }
    try {
        const std::string format = argv[1];
        if (format == "lammps") {
            opp::LammpsDumpTrajectory trajectory(argv[2]);
            const std::size_t index = argc == 4 ? static_cast<std::size_t>(std::stoull(argv[3])) : 0;
            const auto frame = trajectory.read_frame(index);
            std::cout << "Frames: " << trajectory.frame_count() << '\n'
                      << "Selected frame: " << index << '\n'
                      << "Particles: " << frame.particles.count() << '\n'
                      << "Timestep: " << frame.timestep << '\n';
        } else if (format == "xyz") {
            if (argc == 4 && std::string(argv[3]) != "0")
                throw std::runtime_error("XYZ frame indexing is not available yet");
            std::ifstream input(argv[2]);
            if (!input) throw std::runtime_error("Cannot open file");
            const auto frame = opp::XyzReader::read_frame(input);
            std::cout << "Particles: " << frame.particles.count() << '\n';
        } else {
            throw std::runtime_error("Unknown format: " + format);
        }
    } catch (const std::exception& error) {
        std::cerr << "Read error: " << error.what() << '\n';
        return 1;
    }
    return 0;
}
