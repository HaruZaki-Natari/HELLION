#pragma once

#include "pacer.h"
#include <vulkan/vulkan.h>

namespace demonfg {

struct Engine;
Engine* create(PFN_vkGetDeviceProcAddr resolve, VkDevice device, uint32_t timestampBits, float timestampPeriod);
void destroy(Engine* engine);
uint64_t readGpuNs(Engine* engine, uint32_t slot);
Action plan(Engine* engine, uint64_t source, uint32_t slot, float displayHz);
void record(Engine* engine, VkCommandBuffer command, uint32_t slot, VkImageView previous,
            VkImageView current, VkImage output, VkImageView target, VkExtent2D size);

}
