#include "opp/lammps_dump_reader.hpp"
#include "opp/simulation_cell.hpp"
#include "opp/xyz_reader.hpp"
#include <cmath>
#include <iostream>
#include <sstream>
#include <stdexcept>
namespace {void check(bool ok,const char* m){if(!ok)throw std::runtime_error(m);}void test_cell(){opp::SimulationCell c({1,2,3},{4,0,0},{1,3,0},{0.5,0.2,2});opp::SimulationCell::Vec3 f{0.2,0.4,0.7};auto r=c.cartesian_to_fractional(c.fractional_to_cartesian(f));for(int i=0;i<3;++i)check(std::abs(r[i]-f[i])<1e-10,"cell transform");}void test_xyz(){std::istringstream s("2\ncomment\nC 0 1 2\nO 3 4 5\n");auto f=opp::XyzReader::read_frame(s);check(f.particles.count()==2,"XYZ count");check(f.particles.x[1]==3,"XYZ coordinate");}void test_lammps(){std::istringstream s("ITEM: TIMESTEP\n12\nITEM: NUMBER OF ATOMS\n2\nITEM: BOX BOUNDS pp pp pp\n0 10\n0 10\n0 10\nITEM: ATOMS id type x y z\n1 2 1 2 3\n2 1 4 5 6\n");auto f=opp::LammpsDumpReader::read_frame(s);check(f.particles.count()==2,"LAMMPS count");check(f.timestep==12,"LAMMPS timestep");check(f.particles.id[1]==2,"LAMMPS ID");}}
int main(){try{test_cell();test_xyz();test_lammps();}catch(const std::exception& e){std::cerr<<"FAILED: "<<e.what()<<"\n";return 1;}std::cout<<"All tests passed.\n";return 0;}
