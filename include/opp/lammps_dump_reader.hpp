#pragma once
#include "opp/particle_frame.hpp"
#include <istream>
namespace opp { class LammpsDumpReader { public: static FrameData read_frame(std::istream& input); }; }
