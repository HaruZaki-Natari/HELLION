#include "demonfg.h"
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <vector>

#ifdef DEMON_WIDE_TEST
static constexpr VkExtent2D extent{1600, 720};
#else
static constexpr VkExtent2D extent{963, 541};
#endif
static constexpr uint32_t pixels = extent.width * extent.height;
static constexpr VkDeviceSize bytes = pixels * sizeof(uint32_t);
static constexpr VkImageSubresourceRange colorRange{VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1};

int main() {
    VkApplicationInfo application{};
    application.sType = VK_STRUCTURE_TYPE_APPLICATION_INFO;
    application.apiVersion = VK_API_VERSION_1_1;
    VkInstanceCreateInfo instanceInfo{};
    instanceInfo.sType = VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO;
    instanceInfo.pApplicationInfo = &application;
    VkInstance instance{};
    assert(vkCreateInstance(&instanceInfo, nullptr, &instance) == VK_SUCCESS);
    uint32_t count{};
    assert(vkEnumeratePhysicalDevices(instance, &count, nullptr) == VK_SUCCESS && count);
    std::vector<VkPhysicalDevice> devices(count);
    assert(vkEnumeratePhysicalDevices(instance, &count, devices.data()) == VK_SUCCESS);
    const auto physical = devices.front();
    VkPhysicalDeviceProperties props{};
    vkGetPhysicalDeviceProperties(physical, &props);
    vkGetPhysicalDeviceQueueFamilyProperties(physical, &count, nullptr);
    std::vector<VkQueueFamilyProperties> families(count);
    vkGetPhysicalDeviceQueueFamilyProperties(physical, &count, families.data());
    uint32_t family = 0;
    while (family < count && !(families[family].queueFlags & VK_QUEUE_COMPUTE_BIT)) ++family;
    assert(family < count);
    float priority = 1;
    VkDeviceQueueCreateInfo queueInfo{};
    queueInfo.sType = VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO;
    queueInfo.queueFamilyIndex = family;
    queueInfo.queueCount = 1;
    queueInfo.pQueuePriorities = &priority;
    VkDeviceCreateInfo deviceInfo{};
    deviceInfo.sType = VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO;
    deviceInfo.queueCreateInfoCount = 1;
    deviceInfo.pQueueCreateInfos = &queueInfo;
    VkDevice device{};
    assert(vkCreateDevice(physical, &deviceInfo, nullptr, &device) == VK_SUCCESS);
    VkQueue queue{};
    vkGetDeviceQueue(device, family, 0, &queue);
    assert(!demonfg::create(nullptr, device, 0, 0));
    auto* engine = demonfg::create(vkGetDeviceProcAddr, device, families[family].timestampValidBits,
                                   props.limits.timestampPeriod);
    assert(engine);
    VkPhysicalDeviceMemoryProperties memory{};
    vkGetPhysicalDeviceMemoryProperties(physical, &memory);
    auto allocate = [&](VkMemoryRequirements requirements, VkMemoryPropertyFlags flags) {
        VkMemoryAllocateInfo info{};
        info.sType = VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO;
        info.allocationSize = requirements.size;
        for (uint32_t index = 0; index < memory.memoryTypeCount; ++index) {
            if (!(requirements.memoryTypeBits & (1u << index)) ||
                (memory.memoryTypes[index].propertyFlags & flags) != flags) continue;
            info.memoryTypeIndex = index;
            VkDeviceMemory result{};
            assert(vkAllocateMemory(device, &info, nullptr, &result) == VK_SUCCESS);
            return result;
        }
        std::abort();
    };
    VkBufferCreateInfo bufferInfo{};
    bufferInfo.sType = VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO;
    bufferInfo.usage = VK_BUFFER_USAGE_TRANSFER_SRC_BIT | VK_BUFFER_USAGE_TRANSFER_DST_BIT;
    bufferInfo.size = bytes * 3;
    VkBuffer buffer{};
    assert(vkCreateBuffer(device, &bufferInfo, nullptr, &buffer) == VK_SUCCESS);
    VkMemoryRequirements requirements{};
    vkGetBufferMemoryRequirements(device, buffer, &requirements);
    auto host = allocate(requirements, VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | VK_MEMORY_PROPERTY_HOST_COHERENT_BIT);
    assert(vkBindBufferMemory(device, buffer, host, 0) == VK_SUCCESS);
    void* mapped{};
    assert(vkMapMemory(device, host, 0, VK_WHOLE_SIZE, 0, &mapped) == VK_SUCCESS);
    auto* data = static_cast<uint32_t*>(mapped);
    VkImage images[3]{};
    VkImageView views[3]{};
    VkDeviceMemory storage[3]{};
    for (uint32_t index = 0; index < 3; ++index) {
        VkImageCreateInfo image{};
        image.sType = VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO;
        image.imageType = VK_IMAGE_TYPE_2D;
        image.format = VK_FORMAT_R8G8B8A8_UNORM;
        image.extent = {extent.width, extent.height, 1};
        image.mipLevels = image.arrayLayers = 1;
        image.samples = VK_SAMPLE_COUNT_1_BIT;
        image.usage = VK_IMAGE_USAGE_STORAGE_BIT | VK_IMAGE_USAGE_SAMPLED_BIT |
                      VK_IMAGE_USAGE_TRANSFER_DST_BIT | VK_IMAGE_USAGE_TRANSFER_SRC_BIT;
        assert(vkCreateImage(device, &image, nullptr, &images[index]) == VK_SUCCESS);
        vkGetImageMemoryRequirements(device, images[index], &requirements);
        storage[index] = allocate(requirements, VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT);
        assert(vkBindImageMemory(device, images[index], storage[index], 0) == VK_SUCCESS);
        VkImageViewCreateInfo view{};
        view.sType = VK_STRUCTURE_TYPE_IMAGE_VIEW_CREATE_INFO;
        view.image = images[index];
        view.viewType = VK_IMAGE_VIEW_TYPE_2D;
        view.format = image.format;
        view.subresourceRange = colorRange;
        assert(vkCreateImageView(device, &view, nullptr, &views[index]) == VK_SUCCESS);
    }
    VkCommandPoolCreateInfo poolInfo{};
    poolInfo.sType = VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO;
    poolInfo.queueFamilyIndex = family;
    VkCommandPool pool{};
    assert(vkCreateCommandPool(device, &poolInfo, nullptr, &pool) == VK_SUCCESS);
    VkCommandBufferAllocateInfo commands{};
    commands.sType = VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO;
    commands.commandPool = pool;
    commands.commandBufferCount = 1;
    VkCommandBuffer command{};
    assert(vkAllocateCommandBuffers(device, &commands, &command) == VK_SUCCESS);
    auto transition = [&](uint32_t index, VkImageLayout before, VkImageLayout after,
                          VkAccessFlags source, VkAccessFlags destination) {
        VkImageMemoryBarrier barrier{};
        barrier.sType = VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER;
        barrier.srcQueueFamilyIndex = barrier.dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
        barrier.image = images[index];
        barrier.subresourceRange = colorRange;
        barrier.srcAccessMask = source;
        barrier.dstAccessMask = destination;
        barrier.oldLayout = before;
        barrier.newLayout = after;
        vkCmdPipelineBarrier(command, VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                             0, 0, nullptr, 0, nullptr, 1, &barrier);
    };
    auto pattern = [](uint32_t column, uint32_t row) {
        return 0xff000000u | (((column * 2654435761u) ^ (row * 2246822519u)) & 0xffffffu);
    };
    for (uint32_t test = 0; test < 5; ++test) {
        for (uint32_t index = 0; index < pixels; ++index) {
            const uint32_t column = index % extent.width, row = index / extent.width;
            data[index] = test == 2 ? 0xff000000u : pattern(column, row);
            data[index + pixels] = test == 2 ? 0xffffffffu : pattern(column + (test ? 4 : 0), row + (test == 4 ? 2 : 0));
            if (test == 4 && (row == 251 || column == 505))
                data[index] = data[index + pixels] = 0xff00ff00u;
        }
        assert(vkResetCommandPool(device, pool, 0) == VK_SUCCESS);
        VkCommandBufferBeginInfo begin{};
        begin.sType = VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO;
        assert(vkBeginCommandBuffer(command, &begin) == VK_SUCCESS);
        VkBufferImageCopy copy{};
        copy.imageSubresource = {VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1};
        copy.imageExtent = {extent.width, extent.height, 1};
        for (uint32_t index = 0; index < 2; ++index) {
            copy.bufferOffset = bytes * index;
            transition(index, VK_IMAGE_LAYOUT_UNDEFINED, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 0, VK_ACCESS_TRANSFER_WRITE_BIT);
            vkCmdCopyBufferToImage(command, buffer, images[index], VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, &copy);
            transition(index, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, VK_IMAGE_LAYOUT_GENERAL,
                       VK_ACCESS_TRANSFER_WRITE_BIT, VK_ACCESS_SHADER_READ_BIT);
        }
        demonfg::record(engine, command, test % 2, views[0], views[1], images[2], views[2], extent);
        transition(2, VK_IMAGE_LAYOUT_GENERAL, VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                   VK_ACCESS_SHADER_WRITE_BIT, VK_ACCESS_TRANSFER_READ_BIT);
        copy.bufferOffset = bytes * 2;
        vkCmdCopyImageToBuffer(command, images[2], VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, buffer, 1, &copy);
        VkMemoryBarrier download{};
        download.sType = VK_STRUCTURE_TYPE_MEMORY_BARRIER;
        download.srcAccessMask = VK_ACCESS_TRANSFER_WRITE_BIT;
        download.dstAccessMask = VK_ACCESS_HOST_READ_BIT;
        vkCmdPipelineBarrier(command, VK_PIPELINE_STAGE_TRANSFER_BIT, VK_PIPELINE_STAGE_HOST_BIT,
                             0, 1, &download, 0, nullptr, 0, nullptr);
        assert(vkEndCommandBuffer(command) == VK_SUCCESS);
        VkSubmitInfo submit{};
        submit.sType = VK_STRUCTURE_TYPE_SUBMIT_INFO;
        submit.commandBufferCount = 1;
        submit.pCommandBuffers = &command;
        const uint32_t repetitions = test == 3 ? 16 : 1;
        for (uint32_t repeat = 0; repeat < repetitions; ++repeat) {
            assert(vkQueueSubmit(queue, 1, &submit, VK_NULL_HANDLE) == VK_SUCCESS);
            assert(vkQueueWaitIdle(queue) == VK_SUCCESS);
        }
        const auto timeNs = demonfg::readGpuNs(engine, test % 2);
        assert(demonfg::readGpuNs(engine, test % 2) == 0);
        uint32_t correct = 0;
        for (uint32_t index = 0; index < pixels; ++index) {
            const auto result = data[index + pixels * 2];
            const uint32_t column = index % extent.width, row = index / extent.width;
            if (test == 0 || test == 2 || (test == 4 && (row == 251 || column == 505)))
                assert(result == data[index]);
            else if (result == pattern(column + 2, row + (test == 4 ? 1 : 0))) ++correct;
        }
        if (test == 1 || test == 3 || test == 4) {
            std::printf("Exact midpoint pixels: %.2f%%\n", 100.0 * correct / pixels);
            std::fflush(stdout);
            assert(correct > pixels * 95 / 100);
        }
        std::printf("%s: %ux%u test %u (%u submissions), final dispatch %.3f ms\n",
                    props.deviceName, extent.width, extent.height, test, repetitions, timeNs / 1e6);
    }
    demonfg::destroy(engine);
    vkDestroyCommandPool(device, pool, nullptr);
    for (uint32_t index = 0; index < 3; ++index) {
        vkDestroyImageView(device, views[index], nullptr);
        vkDestroyImage(device, images[index], nullptr);
        vkFreeMemory(device, storage[index], nullptr);
    }
    vkUnmapMemory(device, host);
    vkDestroyBuffer(device, buffer, nullptr);
    vkFreeMemory(device, host, nullptr);
    vkDestroyDevice(device, nullptr);
    vkDestroyInstance(instance, nullptr);
    std::puts("PASS: static pixels, horizontal and diagonal motion, fixed HUD, scene cut and slot reuse");
}
