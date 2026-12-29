#include "opp/xyz_reader.hpp"
#include <sstream>
#include <stdexcept>
#include <string>
namespace opp {
FrameData XyzReader::read_frame(std::istream& in){std::string line;if(!std::getline(in,line))throw std::runtime_error("No XYZ frame available");std::size_t n{};try{n=static_cast<std::size_t>(std::stoull(line));}catch(...){throw std::runtime_error("Invalid XYZ particle count");}if(!std::getline(in,line))throw std::runtime_error("Missing XYZ comment line");FrameData f;auto& p=f.particles;p.x.reserve(n);p.y.reserve(n);p.z.reserve(n);p.type.reserve(n);for(std::size_t i=0;i<n;++i){if(!std::getline(in,line))throw std::runtime_error("Truncated XYZ frame");std::istringstream row(line);std::string species;double x{},y{},z{};if(!(row>>species>>x>>y>>z))throw std::runtime_error("Invalid XYZ particle row");p.type.push_back(0);p.x.push_back(x);p.y.push_back(y);p.z.push_back(z);}p.validate();return f;}
}
