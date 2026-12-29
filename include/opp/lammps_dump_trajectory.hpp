#pragma once
#include "opp/particle_frame.hpp"
#include <cstddef>
#include <filesystem>
#include <vector>
namespace opp {
// Lightweight byte-offset index; frames are parsed on demand, not retained.
class LammpsDumpTrajectory {
public:
    explicit LammpsDumpTrajectory(std::filesystem::path path);
    [[nodiscard]] std::size_t frame_count() const noexcept { return offsets_.size(); }
    [[nodiscard]] const std::filesystem::path& path() const noexcept { return path_; }
    [[nodiscard]] FrameData read_frame(std::size_t index) const;
private:
    std::filesystem::path path_;
    std::vector<std::streamoff> offsets_;
};
}
