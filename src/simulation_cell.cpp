#include "opp/simulation_cell.hpp"
#include <cmath>
#include <stdexcept>
namespace opp {
namespace {
double dot(const SimulationCell::Vec3& x,const SimulationCell::Vec3& y){return x[0]*y[0]+x[1]*y[1]+x[2]*y[2];}
SimulationCell::Vec3 cross(const SimulationCell::Vec3& x,const SimulationCell::Vec3& y){return {x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]};}
}
SimulationCell::SimulationCell(Vec3 o,Vec3 a,Vec3 b,Vec3 c):origin_(o),a_(a),b_(b),c_(c){if(std::abs(volume())<1e-14)throw std::invalid_argument("Singular simulation cell");}
SimulationCell::Vec3 SimulationCell::fractional_to_cartesian(const Vec3& f)const{return {origin_[0]+f[0]*a_[0]+f[1]*b_[0]+f[2]*c_[0],origin_[1]+f[0]*a_[1]+f[1]*b_[1]+f[2]*c_[1],origin_[2]+f[0]*a_[2]+f[1]*b_[2]+f[2]*c_[2]};}
SimulationCell::Vec3 SimulationCell::cartesian_to_fractional(const Vec3& p)const{Vec3 r{p[0]-origin_[0],p[1]-origin_[1],p[2]-origin_[2]};auto bc=cross(b_,c_),ca=cross(c_,a_),ab=cross(a_,b_);double d=dot(a_,bc);if(std::abs(d)<1e-14)throw std::runtime_error("Singular simulation cell");return {dot(r,bc)/d,dot(r,ca)/d,dot(r,ab)/d};}
double SimulationCell::volume()const noexcept{return dot(a_,cross(b_,c_));}
}
