#pragma once
#include <cstddef>
#include <cstdint>
#include <stdexcept>
#include <vector>
namespace opp {
struct ParticleFrame {
 std::vector<std::int64_t> id;
 std::vector<int> type;
 std::vector<double> x,y,z;
 [[nodiscard]] std::size_t count() const noexcept { return x.size(); }
 void validate() const {
  const auto n=x.size();
  if(y.size()!=n || z.size()!=n) throw std::runtime_error("Coordinate arrays have inconsistent sizes");
  if(!id.empty() && id.size()!=n) throw std::runtime_error("ID array has inconsistent size");
  if(!type.empty() && type.size()!=n) throw std::runtime_error("Type array has inconsistent size");
 }
};
struct FrameData {
 ParticleFrame particles;
 double origin[3]{0,0,0};
 double cell[3][3]{{1,0,0},{0,1,0},{0,0,1}};
 bool periodic[3]{true,true,true};
 std::int64_t timestep{0};
 bool has_timestep{false};
};
}
