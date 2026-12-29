#include "opp/lammps_dump_reader.hpp"
#include "opp/xyz_reader.hpp"
#include <fstream>
#include <iostream>
#include <string>
int main(int argc,char** argv){if(argc!=3){std::cerr<<"Usage: opp-inspect <xyz|lammps> <file>\n";return 2;}std::ifstream in(argv[2]);if(!in){std::cerr<<"Cannot open file\n";return 1;}try{std::string fmt=argv[1];opp::FrameData f;if(fmt=="xyz")f=opp::XyzReader::read_frame(in);else if(fmt=="lammps")f=opp::LammpsDumpReader::read_frame(in);else throw std::runtime_error("Unknown format: "+fmt);std::cout<<"Particles: "<<f.particles.count()<<"\n";if(f.has_timestep)std::cout<<"Timestep: "<<f.timestep<<"\n";}catch(const std::exception& e){std::cerr<<"Read error: "<<e.what()<<"\n";return 1;}return 0;}
