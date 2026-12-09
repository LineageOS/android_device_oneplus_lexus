#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils:../../../hardware/oplus/extract-utils-ext python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)
from extract_utils_oplus import (
    add_generated_thermal_engine_config,
)

namespace_imports = [
    'hardware/oplus',
    'hardware/qcom-caf/sm8650',
    'vendor/oneplus/sm8650-common',
    'vendor/qcom/opensource/commonsys-intf/display',
]


def lib_fixup_vendor_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_{partition}' if partition == 'vendor' else None

lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    (
        'libhwconfigurationutil',
        'libPanelChaplin',
        'libpwirisfeature',
        'libpwirishalwrapper',
        'vendor.pixelworks.hardware.display@1.0',
        'vendor.pixelworks.hardware.display@1.1',
        'vendor.pixelworks.hardware.display@1.2',
        'vendor.pixelworks.hardware.feature@1.0',
        'vendor.pixelworks.hardware.feature@1.1',
    ): lib_fixup_vendor_suffix,
}

blob_fixups: blob_fixups_user_type = {
    'odm/etc/camera/CameraHWConfiguration.config': blob_fixup()
        .regex_replace('SystemCamera =  0;  0;  0;  0;  1;', 'SystemCamera =  0;  0;  0;  0;  0;')
        .regex_replace('OpenUltraHighResForXts        = false', 'OpenUltraHighResForXts        = true')
        .regex_replace(r'(\[OemSupportedCustomImageSizes0\]\n(?:    ImageSizes.*\n)*)', r'\1    ImageSizes[13] =  8192; 6144    # 4:3        full size\n'),
    ('odm/etc/camera/media_profiles.xml', 'vendor/etc/media_profiles_cliffs_v0.xml'): blob_fixup()
        .regex_replace(r'(cameraId="1" startOffsetMs[\s\S]*?quality="high"[\s\S]*?bitRate=)"\d+"(\s+width=)"1920"(\s+height=)"1080"', r'\1"50000000"\2"3840"\3"2160"')
        .regex_replace(r'(cameraId="1" startOffsetMs[\s\S]*?)(<EncoderProfile quality="qcif")', r'\1<EncoderProfile quality="2160p" fileFormat="mp4" duration="30"><Video codec="h264" bitRate="50000000" width="3840" height="2160" frameRate="30" /><Audio codec="aac" bitRate="156000" sampleRate="48000" channels="2" /></EncoderProfile>\n    \2'),
    'odm/lib64/hw/camera.oemlayer.so': blob_fixup()
        .binary_regex_replace(b'\x68\x3e\x44\xb9\x68\x00\x00\x35\x68\x42\x44\xb9', b'\x68\x3e\x44\xb9\x03\x00\x00\x14\x68\x42\x44\xb9'),
    'odm/lib64/libAlgoProcess.so': blob_fixup()
        .replace_needed('android.hardware.graphics.common-V3-ndk.so', 'android.hardware.graphics.common-V7-ndk.so')
        .replace_needed('android.hardware.graphics.common-V4-ndk.so', 'android.hardware.graphics.common-V7-ndk.so'),
    ('odm/lib64/libCOppLceTonemapAPI.so', 'odm/lib64/libSuperRaw.so', 'odm/lib64/libYTCommon.so', 'odm/lib64/libyuv2.so'): blob_fixup()
        .replace_needed('libstdc++.so', 'libstdc++_vendor.so'),
    ('odm/lib64/libEIS.so', 'odm/lib64/libHIS.so', 'odm/lib64/libOGLManager.so', 'odm/lib64/libOPAlgoCamAiBeautyFaceRetouchCn.so', 'odm/lib64/libOPAlgoCamFaceBeautyCap.so'): blob_fixup()
        .clear_symbol_version('AHardwareBuffer_acquire')
        .clear_symbol_version('AHardwareBuffer_allocate')
        .clear_symbol_version('AHardwareBuffer_describe')
        .clear_symbol_version('AHardwareBuffer_lock')
        .clear_symbol_version('AHardwareBuffer_lockPlanes')
        .clear_symbol_version('AHardwareBuffer_release')
        .clear_symbol_version('AHardwareBuffer_unlock'),
    ('odm/lib64/libarcsoft_high_dynamic_range_v4.so', 'odm/lib64/libarcsoft_turbo_fusion_raw_portrait_super_night.so'): blob_fixup()
        .clear_symbol_version('remote_handle_close')
        .clear_symbol_version('remote_handle_invoke')
        .clear_symbol_version('remote_handle_open')
        .clear_symbol_version('remote_register_buf_attr')
        .clear_symbol_version('remote_register_buf')
        .clear_symbol_version('rpcmem_alloc')
        .clear_symbol_version('rpcmem_free')
        .clear_symbol_version('rpcmem_to_fd'),
    (
        'vendor/lib64/libdpps.so',
        'vendor/lib64/libsnapdragoncolor-manager.so',
    ): blob_fixup()
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v34.so'),
    'vendor/etc/libnfc-nci.conf': blob_fixup()
        .regex_replace('NFC_DEBUG_ENABLED=1', 'NFC_DEBUG_ENABLED=0'),
    'vendor/etc/libnfc-nxp.conf': blob_fixup()
        .regex_replace('(NXPLOG_.*_LOGLEVEL)=0x03', '\\1=0x02')
        .regex_replace('NFC_DEBUG_ENABLED=1', 'NFC_DEBUG_ENABLED=0'),
    'vendor/lib64/hw/camera.qcom.sm8650.so': blob_fixup()
        .binary_regex_replace(b'\x01\x14\x00\x54\xe6\xa7\x41\xb9\xe6\x14\x00\x34\xfb\xdb\x40\xf9', b'\x01\x14\x00\x54\xe6\xa7\x41\xb9\xa7\x00\x00\x14\xfb\xdb\x40\xf9')
        .binary_regex_replace(b'\x3e\x00\x80\x52\xe6\xa7\x41\xb9\x66\xeb\xff\x35\xf9\xdb\x40\xf9', b'\x3e\x00\x80\x52\xe6\xa7\x41\xb9\x1f\x20\x03\xd5\xf9\xdb\x40\xf9')
        .binary_regex_replace(b'\x21\x0b\x00\x54\xe9\xa7\x41\xb9\x09\x0c\x00\x34\xf0\x97\x40\xf9', b'\x21\x0b\x00\x54\xe9\xa7\x41\xb9\x60\x00\x00\x14\xf0\x97\x40\xf9')
        .binary_regex_replace(b'\x3e\x00\x80\x52\xe9\xa7\x41\xb9\x49\xf4\xff\x35\xed\xa3\x40\xf9', b'\x3e\x00\x80\x52\xe9\xa7\x41\xb9\x1f\x20\x03\xd5\xed\xa3\x40\xf9')
        .binary_regex_replace(b'\x9f\x00\x14\x6b\x60\xd3\x44\x7a\x4b\x00\x00\x54\x6a\x8c\xfe\x34\xf7\x4b\x40\xf9', b'\x9f\x00\x14\x6b\x60\xd3\x44\x7a\x1f\x20\x03\xd5\x63\xf4\xff\x17\xf7\x4b\x40\xf9'),
    'vendor/lib64/libcamera2ndk_vendor.so': blob_fixup()
        .replace_needed('android.frameworks.cameraservice.device-V1-ndk.so', 'android.frameworks.cameraservice.device-V3-ndk.so')
        .replace_needed('android.frameworks.cameraservice.service-V1-ndk.so', 'android.frameworks.cameraservice.service-V3-ndk.so'),
    'vendor/lib64/libcwb_qcom_aidl.so': blob_fixup()
        .add_needed('libui_shim.so'),
}  # fmt: skip

module = ExtractUtilsModule(
    'lexus',
    'oneplus',
    namespace_imports=namespace_imports,
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    add_firmware_proprietary_file=True,
)

add_generated_thermal_engine_config(module)

if __name__ == '__main__':
    utils = ExtractUtils.device_with_common(
        module, 'sm8650-common', module.vendor
    )
    utils.run()
