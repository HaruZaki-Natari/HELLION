#include "demonfg.h"
#include "demon_midpoint.h"
#include <chrono>
#include <memory>
#include <new>

namespace demonfg {

struct Engine {
    VkDevice device{};
    VkSampler sampler{};
    VkDescriptorSetLayout bindings{};
    VkDescriptorPool pool{};
    VkDescriptorSet sets[2]{};
    VkPipelineLayout layout{};
    VkPipeline pipeline{};
    VkQueryPool timestamps{};
    bool pending[2]{};
    uint64_t timestampMask{};
    double period{};
    Pacer pacer;

    PFN_vkDestroyDescriptorSetLayout destroyBindings{};
    PFN_vkDestroySampler destroySampler{};
    PFN_vkDestroyDescriptorPool destroyPool{};
    PFN_vkDestroyPipelineLayout destroyLayout{};
    PFN_vkDestroyPipeline destroyPipeline{};
    PFN_vkDestroyQueryPool destroyQueries{};
    PFN_vkUpdateDescriptorSets update{};
    PFN_vkCmdPipelineBarrier barrier{};
    PFN_vkCmdBindPipeline bindPipeline{};
    PFN_vkCmdBindDescriptorSets bindSets{};
    PFN_vkCmdDispatch dispatch{};
    PFN_vkCmdResetQueryPool resetQueries{};
    PFN_vkCmdWriteTimestamp timestamp{};
    PFN_vkGetQueryPoolResults query{};

    ~Engine() {
        if (timestamps) destroyQueries(device, timestamps, nullptr);
        if (pipeline) destroyPipeline(device, pipeline, nullptr);
        if (layout) destroyLayout(device, layout, nullptr);
        if (pool) destroyPool(device, pool, nullptr);
        if (bindings) destroyBindings(device, bindings, nullptr);
        if (sampler) destroySampler(device, sampler, nullptr);
    }
};

Engine* create(PFN_vkGetDeviceProcAddr resolve, VkDevice device, uint32_t timestampBits, float timestampPeriod) {
    if (!resolve || !device) return nullptr;
    std::unique_ptr<Engine> engine(new (std::nothrow) Engine{});
    if (!engine) return nullptr;
    engine->device = device;
#define DEMON_PROC(name) reinterpret_cast<PFN_vk##name>(resolve(device, "vk" #name))
    const auto createBindings = DEMON_PROC(CreateDescriptorSetLayout);
    const auto createSampler = DEMON_PROC(CreateSampler);
    engine->destroySampler = DEMON_PROC(DestroySampler);
    const auto createPool = DEMON_PROC(CreateDescriptorPool);
    const auto allocate = DEMON_PROC(AllocateDescriptorSets);
    const auto createLayout = DEMON_PROC(CreatePipelineLayout);
    const auto createModule = DEMON_PROC(CreateShaderModule);
    const auto destroyModule = DEMON_PROC(DestroyShaderModule);
    const auto createPipeline = DEMON_PROC(CreateComputePipelines);
    const auto createQueries = DEMON_PROC(CreateQueryPool);
    engine->destroyBindings = DEMON_PROC(DestroyDescriptorSetLayout);
    engine->destroyPool = DEMON_PROC(DestroyDescriptorPool);
    engine->destroyLayout = DEMON_PROC(DestroyPipelineLayout);
    engine->destroyPipeline = DEMON_PROC(DestroyPipeline);
    engine->destroyQueries = DEMON_PROC(DestroyQueryPool);
    engine->update = DEMON_PROC(UpdateDescriptorSets);
    engine->barrier = DEMON_PROC(CmdPipelineBarrier);
    engine->bindPipeline = DEMON_PROC(CmdBindPipeline);
    engine->bindSets = DEMON_PROC(CmdBindDescriptorSets);
    engine->dispatch = DEMON_PROC(CmdDispatch);
    engine->resetQueries = DEMON_PROC(CmdResetQueryPool);
    engine->timestamp = DEMON_PROC(CmdWriteTimestamp);
    engine->query = DEMON_PROC(GetQueryPoolResults);
#undef DEMON_PROC
    if (!createBindings || !createPool || !allocate || !createLayout || !createModule ||
        !destroyModule || !createPipeline || !engine->destroyBindings || !engine->destroyPool ||
        !engine->destroyLayout || !engine->destroyPipeline || !engine->update || !engine->barrier ||
        !engine->bindPipeline || !engine->bindSets || !engine->dispatch) return nullptr;

    VkSamplerCreateInfo samplerInfo{};
    samplerInfo.sType = VK_STRUCTURE_TYPE_SAMPLER_CREATE_INFO;
    if (!createSampler || !engine->destroySampler ||
        createSampler(device, &samplerInfo, nullptr, &engine->sampler) != VK_SUCCESS) return nullptr;
    VkDescriptorSetLayoutBinding bindings[] = {
        {0, VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER, 1, VK_SHADER_STAGE_COMPUTE_BIT, &engine->sampler},
        {1, VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER, 1, VK_SHADER_STAGE_COMPUTE_BIT, &engine->sampler},
        {2, VK_DESCRIPTOR_TYPE_STORAGE_IMAGE, 1, VK_SHADER_STAGE_COMPUTE_BIT, nullptr}
    };
    VkDescriptorSetLayoutCreateInfo bindingInfo{};
    bindingInfo.sType = VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO;
    bindingInfo.bindingCount = 3;
    bindingInfo.pBindings = bindings;
    if (createBindings(device, &bindingInfo, nullptr, &engine->bindings) != VK_SUCCESS) return nullptr;
    VkDescriptorPoolSize images[] = {{VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER, 4}, {VK_DESCRIPTOR_TYPE_STORAGE_IMAGE, 2}};
    VkDescriptorPoolCreateInfo poolInfo{};
    poolInfo.sType = VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO;
    poolInfo.maxSets = 2;
    poolInfo.poolSizeCount = 2;
    poolInfo.pPoolSizes = images;
    if (createPool(device, &poolInfo, nullptr, &engine->pool) != VK_SUCCESS) return nullptr;
    VkDescriptorSetLayout layouts[] = {engine->bindings, engine->bindings};
    VkDescriptorSetAllocateInfo allocation{};
    allocation.sType = VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO;
    allocation.descriptorPool = engine->pool;
    allocation.descriptorSetCount = 2;
    allocation.pSetLayouts = layouts;
    if (allocate(device, &allocation, engine->sets) != VK_SUCCESS) return nullptr;
    VkPipelineLayoutCreateInfo layoutInfo{};
    layoutInfo.sType = VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO;
    layoutInfo.setLayoutCount = 1;
    layoutInfo.pSetLayouts = &engine->bindings;
    if (createLayout(device, &layoutInfo, nullptr, &engine->layout) != VK_SUCCESS) return nullptr;
    VkShaderModuleCreateInfo moduleInfo{};
    moduleInfo.sType = VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO;
    moduleInfo.codeSize = sizeof(demon_midpoint);
    moduleInfo.pCode = demon_midpoint;
    VkShaderModule module{};
    if (createModule(device, &moduleInfo, nullptr, &module) != VK_SUCCESS) return nullptr;
    VkComputePipelineCreateInfo pipelineInfo{};
    pipelineInfo.sType = VK_STRUCTURE_TYPE_COMPUTE_PIPELINE_CREATE_INFO;
    pipelineInfo.layout = engine->layout;
    pipelineInfo.stage.sType = VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO;
    pipelineInfo.stage.module = module;
    pipelineInfo.stage.stage = VK_SHADER_STAGE_COMPUTE_BIT;
    pipelineInfo.stage.pName = "main";
    const auto result = createPipeline(device, VK_NULL_HANDLE, 1, &pipelineInfo, nullptr, &engine->pipeline);
    destroyModule(device, module, nullptr);
    if (result != VK_SUCCESS) return nullptr;

    if (timestampBits && timestampBits <= 64 && timestampPeriod > 0 && createQueries && engine->destroyQueries &&
        engine->resetQueries && engine->timestamp && engine->query) {
        VkQueryPoolCreateInfo info{};
        info.sType = VK_STRUCTURE_TYPE_QUERY_POOL_CREATE_INFO;
        info.queryType = VK_QUERY_TYPE_TIMESTAMP;
        info.queryCount = 4;
        if (createQueries(device, &info, nullptr, &engine->timestamps) == VK_SUCCESS) {
            engine->timestampMask = UINT64_MAX >> (64 - timestampBits);
            engine->period = timestampPeriod;
        } else {
            engine->timestamps = VK_NULL_HANDLE;
        }
    }
    return engine.release();
}

void destroy(Engine* engine) {
    delete engine;
}

uint64_t readGpuNs(Engine* engine, uint32_t slot) {
    if (!engine->pending[slot]) return 0;
    engine->pending[slot] = false;
    uint64_t results[2]{};
    if (engine->query(engine->device, engine->timestamps, slot * 2, 2, sizeof(results), results,
                      sizeof(uint64_t), VK_QUERY_RESULT_64_BIT) != VK_SUCCESS) return 0;
    const uint64_t ticks = (results[1] - results[0]) & engine->timestampMask;
    return static_cast<uint64_t>(std::min(ticks * engine->period, 1e9));
}

Action plan(Engine* engine, uint64_t source, uint32_t slot, float displayHz) {
    const auto elapsed = std::chrono::steady_clock::now().time_since_epoch();
    const auto now = std::chrono::duration_cast<std::chrono::nanoseconds>(elapsed).count();
    engine->pacer.observe(readGpuNs(engine, slot), now);
    return engine->pacer.plan(source, slot, now, displayHz);
}

void record(Engine* engine, VkCommandBuffer command, uint32_t slot, VkImageView previous,
            VkImageView current, VkImage output, VkImageView target, VkExtent2D size) {
    const VkImageView views[]{previous, current, target};
    VkDescriptorImageInfo images[3]{};
    VkWriteDescriptorSet writes[3]{};
    for (uint32_t index = 0; index < 3; ++index) {
        images[index] = {VK_NULL_HANDLE, views[index], VK_IMAGE_LAYOUT_GENERAL};
        writes[index].sType = VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET;
        writes[index].dstSet = engine->sets[slot];
        writes[index].dstBinding = index;
        writes[index].descriptorCount = 1;
        writes[index].descriptorType = index == 2 ? VK_DESCRIPTOR_TYPE_STORAGE_IMAGE : VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER;
        writes[index].pImageInfo = &images[index];
    }
    engine->update(engine->device, 3, writes, 0, nullptr);
    VkImageMemoryBarrier ready{};
    ready.sType = VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER;
    ready.srcQueueFamilyIndex = ready.dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
    ready.oldLayout = VK_IMAGE_LAYOUT_UNDEFINED;
    ready.newLayout = VK_IMAGE_LAYOUT_GENERAL;
    ready.dstAccessMask = VK_ACCESS_SHADER_WRITE_BIT;
    ready.image = output;
    ready.subresourceRange = {VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1};
    engine->barrier(command, VK_PIPELINE_STAGE_TRANSFER_BIT | VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,
                    VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT, 0, 0, nullptr, 0, nullptr, 1, &ready);
    engine->bindPipeline(command, VK_PIPELINE_BIND_POINT_COMPUTE, engine->pipeline);
    engine->bindSets(command, VK_PIPELINE_BIND_POINT_COMPUTE, engine->layout, 0, 1, &engine->sets[slot], 0, nullptr);
    if (engine->timestamps) {
        engine->resetQueries(command, engine->timestamps, slot * 2, 2);
        engine->timestamp(command, VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT, engine->timestamps, slot * 2);
    }
    engine->dispatch(command, (size.width + 15) / 16, (size.height + 15) / 16, 1);
    if (engine->timestamps) {
        engine->timestamp(command, VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT, engine->timestamps, slot * 2 + 1);
        engine->pending[slot] = true;
    }
}

}
