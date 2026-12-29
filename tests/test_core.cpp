#include "opp/lammps_dump_reader.hpp"
#include "opp/lammps_dump_trajectory.hpp"
#include "opp/simulation_cell.hpp"
#include "opp/xyz_reader.hpp"
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
namespace {
void check(bool ok, const char* message) { if (!ok) throw std::runtime_error(message); }
void test_cell() {
    opp::SimulationCell cell({1,2,3},{4,0,0},{1,3,0},{0.5,0.2,2});
    opp::SimulationCell::Vec3 f{0.2,0.4,0.7};
    const auto back=cell.cartesian_to_fractional(cell.fractional_to_cartesian(f));
    for(int i=0;i<3;++i) check(std::abs(back[i]-f[i])<1e-10,"cell transform");
}
void test_xyz() {
    std::istringstream input("2\ncomment\nC 0 1 2\nO 3 4 5\n");
    const auto frame=opp::XyzReader::read_frame(input);
    check(frame.particles.count()==2,"XYZ count");
    check(frame.particles.x[1]==3,"XYZ coordinate");
}
void test_lammps_reader() {
    std::istringstream input("ITEM: TIMESTEP\n12\nITEM: NUMBER OF ATOMS\n2\nITEM: BOX BOUNDS pp pp pp\n0 10\n0 10\n0 10\nITEM: ATOMS id type x y z\n1 2 1 2 3\n2 1 4 5 6\n");
    const auto frame=opp::LammpsDumpReader::read_frame(input);
    check(frame.particles.count()==2,"LAMMPS count");
    check(frame.timestep==12,"LAMMPS timestep");
    check(frame.particles.id[1]==2,"LAMMPS ID");
}
void test_lammps_trajectory_index() {
    const auto path=std::filesystem::temp_directory_path()/"opp_multiframe_test.dump";
    {
        std::ofstream out(path);
        out << "ITEM: TIMESTEP\n10\nITEM: NUMBER OF ATOMS\n1\nITEM: BOX BOUNDS pp pp pp\n0 5\n0 5\n0 5\nITEM: ATOMS id type x y z\n1 1 1 2 3\n";
        out << "ITEM: TIMESTEP\n20\nITEM: NUMBER OF ATOMS\n2\nITEM: BOX BOUNDS pp pp pp\n0 5\n0 5\n0 5\nITEM: ATOMS id type x y z\n1 1 1 1 1\n2 2 2 2 2\n";
    }
    try {
        const opp::LammpsDumpTrajectory trajectory(path);
        check(trajectory.frame_count()==2,"trajectory frame count");
        const auto second=trajectory.read_frame(1);
        check(second.timestep==20,"random-access timestep");
        check(second.particles.count()==2,"random-access particle count");
        bool threw=false;
        try { (void)trajectory.read_frame(2); } catch(const std::out_of_range&) { threw=true; }
        check(threw,"out-of-range frame must throw");
    } catch (...) {
        std::filesystem::remove(path);
        throw;
    }
    std::filesystem::remove(path);
}
}
int main() {
    try { test_cell(); test_xyz(); test_lammps_reader(); test_lammps_trajectory_index(); }
    catch(const std::exception& error) { std::cerr<<"FAILED: "<<error.what()<<'\n'; return 1; }
    std::cout<<"All OpenParticle Pro tests passed.\n";
    return 0;
}
