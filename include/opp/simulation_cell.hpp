#pragma once
#include <array>
namespace opp {
class SimulationCell {
public:
 using Vec3=std::array<double,3>;
 SimulationCell(Vec3 origin,Vec3 a,Vec3 b,Vec3 c);
 [[nodiscard]] Vec3 fractional_to_cartesian(const Vec3& f) const;
 [[nodiscard]] Vec3 cartesian_to_fractional(const Vec3& p) const;
 [[nodiscard]] double volume() const noexcept;
private:
 Vec3 origin_,a_,b_,c_;
};
}
