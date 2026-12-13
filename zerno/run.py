"""
Zernio posting and Bright Data post-generation helpers.

Bright Data commands return a snapshot_id after submission. Result polling,
downloads, and file saving are commented out; dirout and dir_asset are unused.

CLI examples:
  source "ztmp/env_gitignore.sh"
  python uinterface/zernio/run.py create_post --prompt="Write a post about APIs"
  python uinterface/zernio/run.py search_googleai \
    --query="Best API design practices" --dirout="ztmp/out.txt"
  python uinterface/zernio/run.py send_post --subreddit="mysub" \
    --title="My title" --post_markdown="My post"


curl -X GET "https://api.indexjump.com/index?url=https%3A%2F%2Fexample.com&token=YOUR_TOKEN"



"""

from typing import List, Dict, Tuple, Optional, Any, Union
from dataclasses import dataclass
import os,sys
import fire

import json
import random
import re
import uuid
import time
from datetime import datetime, timezone

import requests

def log_info(*s):
  print(*s)

log_error = log_info
log_trace = log_info
log_warning = log_info

# gd_m7aof0k82r803d5bjm

ZERNIO_URL = "https://zernio.com/api/v1"
BRIGHT_DATA_URL = "https://api.brightdata.com"
BRIGHT_DATA_CHATGPT_DATASET = "gd_m7aof0k82r803d5bjm"
BRIGHT_DATA_GOOGLEAI_DATASET = "gd_mcswdt6z2elth3zqr2"



##----------------------------------------------------
# Keep each URL block below 1,800 characters without splitting URL/title rows.
URL_LIST_ALL = [
    """
       -  https://www.reddit.com/r/v_modal/comments/1xyok06/news_awesome_jev_system_one_toolkit_typesafe_ai/
       -  https://www.reddit.com/r/v_modal/comments/1xylyhs/news_visual_video_search_on_x/
       -  https://www.reddit.com/r/v_modal/comments/1xw2tn3/news_conference_on_robot_learning_2026_world/
       -  https://www.reddit.com/r/v_modal/comments/1xr13et/news_visual_search_inside_video_content_fashion/
       -  https://www.reddit.com/r/v_modal/comments/1xkby3s/news_rokid_ai_smart_glasses_sdk_technical_review/
       -  https://www.reddit.com/r/v_modal/comments/1xhork0/news_nvidia_full_stack_isaac_physical_ai_platform/
       -  https://www.reddit.com/r/v_modal/comments/1xgtiem/news_google_intrinsic_community_platform_for/

    """,

    """
       -  https://www.reddit.com/r/v_modal/comments/1xf402x/visual_video_search_for_mobile_in_real_estate/
       -  https://www.reddit.com/r/v_modal/comments/1xeaoq9/visual_search_inside_architecture_real_estate/
       -  https://www.reddit.com/r/v_modal/comments/1xdgdn3/news_iphone_duo_app_for_music_creation_and_mixing/
       -  https://www.reddit.com/r/v_modal/comments/1xau5e7/google_intrinsic_technical_deep_dive_in/
       -  https://www.reddit.com/r/v_modal/comments/1x9y7fb/news_technical_report_for_visual_video_search/
       -  https://www.reddit.com/r/v_modal/comments/1x9wp4v/reply_earns_nvidia_physical_ai_specialization_for/
       -  https://www.reddit.com/r/v_modal/comments/1x86ifj/how_can_flutter_applications_efficiently_process/
       -  https://www.reddit.com/r/v_modal/comments/1x7hjlm/news_ai_agent_coding_for_real_world_coding/
       -  https://www.reddit.com/r/v_modal/comments/1x6xcy7/what_are_the_biggest_performance_challenges_when/

    """, 

    """
    url	title
    https://x.com/vmodal_ai
    https://www.v-modal.com/developers
    https://www.v-modal.com/physical_ai_robotics
    https://www.v-modal.com/blog/google-intrisinc-robotics-os-ecosystem
    https://www.v-modal.com/guides
    https://www.reddit.com/r/v_modal/comments/1wv0nkt/news_nvidia_jetson_thor_advanced_physical_ai_with/	News: Nvidia Jetson Thor: Advanced Physical AI with visual vision platform
    https://www.reddit.com/r/v_modal/comments/1wu2wib/news_higgsfield_cinema_studio_for_video/	News : Higgsfield Cinema Studio for video generation control
    https://www.reddit.com/r/v_modal/comments/1wt8be8/news_apple_smart_glasses_expected_to_launch_on/	News: Apple Smart Glasses expected to launch on 2027
    https://www.reddit.com/r/v_modal/comments/1wt2m8x/iphone_duo_demo_travel_app_with_visual_search/	Iphone Duo : Demo travel app with visual search inside video
    https://www.reddit.com/r/v_modal/comments/1ws4ccp/is_ros_2_deepstream_still_the_standard_stack_for/	Is ROS 2 + DeepStream still the standard stack for multi-camera robotics vision, or is something newer taking over?
    https://www.reddit.com/r/v_modal/comments/1wrm8mg/nvidia_isaac_sim_learning_for_physical_ai/	Nvidia Isaac Sim Learning for Physical AI / Robotics vision learning
    https://www.reddit.com/r/v_modal/comments/1wrbw58/flutter_sdk_pub_dev_package_visual_video_search/	Flutter SDK pub dev package : Visual Video Search SDK
    https://www.reddit.com/r/v_modal/comments/1wqrhbk/meta_smart_glasses_sdk_technical_summary/	Meta Smart Glasses SDK technical summary
    https://www.reddit.com/r/v_modal/comments/1wqp8ey/iphone_duo_sdk_for_video_search_on_ios_mobile_or/	Iphone Duo SDK for video search on IOS mobile or MacOS
    https://www.reddit.com/r/v_modal/comments/1wqdq46/iphone_duo_technical_changes_from_ios_271_xcode/	Iphone Duo: technical changes from iOS 27.1 / XCode SDK
    """,

    """
    url	title
    https://x.com/vmodal_ai
    https://www.v-modal.com/developers
    https://www.v-modal.com/physical_ai_robotics
    https://www.v-modal.com/blog/google-intrisinc-robotics-os-ecosystem
    https://www.v-modal.com/guides
    https://www.reddit.com/r/v_modal/comments/1wpwr53/video_editor_alternative_to_capcut_for_video/	Video Editor: Alternative to CapCut for video editing on mobile
    https://www.reddit.com/r/v_modal/comments/1wov9bh/news_meta_unveils_3_new_smart_glasses_with_ai/	News: Meta unveils 3 new smart glasses : with AI support and privacy enabled
    https://www.reddit.com/r/v_modal/comments/1wnx56y/news_google_instrinsic_physical_airobotics_os/	News: Google Instrinsic Physical ai/Robotics OS being released publicly
    https://www.reddit.com/r/v_modal/comments/1wnz7a3/in_flutter_how_to_manage_state_across_app/	In flutter, how to manage state across app lifecycle changes ?
    https://www.reddit.com/r/v_modal/comments/1wn2s8b/news_android_swift_flutter_conferences_in_october/	News: Android, Swift, Flutter conferences in october 2026
    """,

    """
    url	title
    https://www.v-modal.com/developers
    https://www.v-modal.com/guides
    https://www.v-modal.com/blog/google-intrisinc-robotics-os-ecosystem
    https://www.reddit.com/r/v_modal/comments/1wnz7a3/in_flutter_how_to_manage_state_across_app/	In flutter, how to manage state across app lifecycle changes ?
    https://www.reddit.com/r/v_modal/comments/1wn2s8b/news_android_swift_flutter_conferences_in_october/	News: Android, Swift, Flutter conferences in october 2026
    https://www.reddit.com/r/v_modal/comments/1wm9cmf/news_physical_ai_visual_software_stack_at_nvidia/	News: Physical AI Visual Software stack at Nvidia GTC 2026
    https://www.reddit.com/r/v_modal/comments/1wm4rbs/news_google_to_release_first_smart_glasses_in/	News: Google to release first smart glasses in november 2026
    https://www.reddit.com/r/v_modal/comments/1wm5y34/meta_connect_new_ai_smart_glasses_a_mixed_reality/	Meta Connect: New AI smart glasses, a mixed reality headset Phoenix
    https://www.reddit.com/r/v_modal/comments/1wm5m3m/is_visual_memory_different_from_image_recognition/	Is visual memory different from image recognition?
    https://www.reddit.com/r/v_modal/comments/1wljais/some_demo_app_built_with_video_search_as_features/	Some demo app built with video search as features.
    https://www.reddit.com/r/v_modal/comments/1wlav9x/how_do_you_find_one_exact_moment_in_a_long_video/	How do you find one exact moment in a long video?
    https://www.reddit.com/r/v_modal/comments/1wku1pz/why_does_video_search_rely_so_much_on_transcripts/	Why does video search rely so much on transcripts?
    https://www.reddit.com/r/v_modal/comments/1wkmk7l/ask_anything_about_vmodal_sdk_usage/	Ask anything about vmodal SDK usage
    https://www.reddit.com/r/v_modal/comments/1wipnmp/demo_visual_ai_video_search_cctv_video_dashcam/	Demo Visual AI Video Search : CCTV video, DashCam, street video
    """,

    """
    url	title
    https://www.v-modal.com/developers
    https://www.v-modal.com/physical_ai_robotics
    https://www.reddit.com/r/v_modal/comments/1whprd1/beyond_cctv_is_continuous_personal_video_search/	Beyond CCTV: Is continuous personal video search the future of digital memory?
    https://www.reddit.com/r/v_modal/comments/1wgwcgt/beautiful_travel_app_with_ai_video_search/	Beautiful travel app with AI video search
    https://www.reddit.com/r/v_modal/comments/1wfe98v/what_are_the_main_framework_for_visual_video/	What are the main framework for visual video search inside cctv ?
    https://www.reddit.com/r/v_modal/comments/1wfbjxo/whats_a_surprisingly_good_use_for_a_phone_camera/	What's a surprisingly good use for a phone camera that you've seen?
    https://www.reddit.com/r/v_modal/comments/1wf1v19/what_are_the_native_potential_apps_for_iphone_duo/	What are the native potential apps for Iphone Duo screen layout ?
    https://www.reddit.com/r/v_modal/comments/1weekfo/what_are_the_main_use_cases_of_ai_video_search/	What are the main use cases of AI Video Search ?
    https://www.reddit.com/r/v_modal/comments/1we2lof/visual_video_search_with_iphone_duo_layout/	Visual video search with Iphone Duo layout
    https://www.reddit.com/r/v_modal/comments/1wdz6e3/best_animation_library_for_mobile_ui_android/	Best animation library for mobile UI (android kotlin / Flutter )
    https://www.reddit.com/r/v_modal/comments/1w8r4gj/sdk_for_physical_ai_robotics_data_flow_streaming/	SDK for physical AI , Robotics data flow - streaming search into visual video, telemetry data
    https://www.reddit.com/r/v_modal/comments/1w8npt9/smart_glasses_sdk_for_visual_search_memory_recall/	Smart Glasses SDK for visual search - memory- recall video images
    """,

    """
    url	title
    https://x.com/vmodal_ai
    https://www.v-modal.com/developers
    https://www.v-modal.com/guides
    https://www.reddit.com/r/v_modal/comments/1w7ndlh/main_vision_frameworks_for_ros_in_physical_ai_or/	Main vision frameworks for ROS in physical AI or in robotics vision
    https://www.reddit.com/r/v_modal/comments/1w73j5w/testing_vmodals_flutter_sdk_in_a_small_video/	Testing V-Modal's Flutter SDK in a small video search app
    https://www.reddit.com/r/v_modal/comments/1w70cdt/you_can_search_video_with_a_photo_not_just_text/	You can search video with a photo, not just text
    https://www.reddit.com/r/v_modal/comments/1w6ximv/vision_stack_in_robotics_physical_ai_domain/	Vision stack in robotics , physical ai domain ?
    https://www.reddit.com/r/v_modal/comments/1w6a2y1/v_rag_or_visual_context_engineering_or_video/	V RAG or Visual Context Engineering or Video Context Engineering
    https://www.reddit.com/r/v_modal/comments/1w64jw9/how_to_use_vmodal_with_a_dashcam/	How to use VModal with a DashCam
    """,

    """
    url	title
    "https://x.com/vmodal_ai"
    https://www.v-modal.com/developers
    https://www.reddit.com/r/v_modal/comments/1w73j5w/testing_vmodals_flutter_sdk_in_a_small_video/	Testing V-Modal's Flutter SDK in a small video search app
    https://www.reddit.com/r/v_modal/comments/1w70cdt/you_can_search_video_with_a_photo_not_just_text/	You can search video with a photo, not just text
    https://www.reddit.com/r/v_modal/comments/1w6ximv/vision_stack_in_robotics_physical_ai_domain/	Vision stack in robotics , physical ai domain ?
    https://www.reddit.com/r/v_modal/comments/1w6a2y1/v_rag_or_visual_context_engineering_or_video/	V RAG or Visual Context Engineering or Video Context Engineering
    https://www.reddit.com/r/v_modal/comments/1w64jw9/how_to_use_vmodal_with_a_dashcam/	How to use VModal with a DashCam
    https://www.reddit.com/r/v_modal/comments/1w5tdqo/what_are_the_main_pain_in_video_or_image_search/	What are the main pain in video or image search toolkits ?
    https://www.reddit.com/r/v_modal/comments/1w587vv/tested_new_mobile_sdk_on_visual_video_search_on_a/	Tested new mobile SDK on visual video search on a sport soccer streaming video
    https://www.reddit.com/r/v_modal/comments/1w53ors/built_a_crossplatform_flutter_video_search_app/	Built a cross-platform Flutter video search App: Some feedback
    https://www.reddit.com/r/v_modal/comments/1w2d2kq/video_search_is_greatly_simplified_with_vmodal_ai/	Video Search is greatly simplified with v-modal AI SDK
    https://www.reddit.com/r/v_modal/comments/1w2aj2h/ecovision_wildsense_search_into_wildlife_footage/	EcoVision - WildSense - search into wildlife footage for environment preservation.
    https://www.reddit.com/r/v_modal/comments/1w1lm1f/save_your_time_building_videoimage_search_app/	Save your time, building video/image search app with VModal sdk
    """,

    """
    url	title
    https://x.com/vmodal_ai
    https://www.v-modal.com/developers
    https://www.v-modal.com/guides
    https://www.reddit.com/r/v_modal/comments/1w1hccg/simple_flutter_build/	Simple Flutter build
    https://www.reddit.com/r/v_modal/comments/1w10z3l/tested_the_vmodal_android_sdk_03_fullapp/	Tested the V-Modal Android SDK (03_fullapp) — Incredible developer experience & lightning-fast visual search! 🚀
    https://www.reddit.com/r/v_modal/comments/1w0wtod/tried_vmodal_flutter_sdk_for_visual_search/	Tried V-Modal Flutter SDK for visual search
    https://www.reddit.com/r/v_modal/comments/1w0i84n/created_video_trimming_flutter_app_with_v_modal/	created video trimming flutter app with v_modal sdk.
    https://www.reddit.com/r/v_modal/comments/1w00i25/built_two_sample_demo_apps_with_vmodalflutter_sdk/	Built two sample demo apps with Vmodal-Flutter SDK
    https://www.reddit.com/r/v_modal/comments/1vz9til/tried_the_vmodal_flutter_sdk_on_a_fresh_project/	Tried the VModal Flutter SDK on a fresh project
    https://www.reddit.com/r/v_modal/comments/1vywj0e/japanese_article_about_the_visual_search_vmodal/	Japanese article about the visual search V-Modal
    """,

    """
    url	title
    https://www.v-modal.com/developers 
    https://www.v-modal.com/guides
    https://www.v-modal.com/physical_ai_robotics
    https://www.reddit.com/r/v_modal/comments/1w0i84n/created_video_trimming_flutter_app_with_v_modal/	created video trimming flutter app with v_modal sdk.
    https://www.reddit.com/r/v_modal/comments/1w00i25/built_two_sample_demo_apps_with_vmodalflutter_sdk/	Built two sample demo apps with Vmodal-Flutter SDK
    https://www.reddit.com/r/v_modal/comments/1vz9til/tried_the_vmodal_flutter_sdk_on_a_fresh_project/	Tried the VModal Flutter SDK on a fresh project
    https://www.reddit.com/r/v_modal/comments/1vywj0e/japanese_article_about_the_visual_search_vmodal/	Japanese article about the visual search V-Modal
    https://www.reddit.com/r/v_modal/comments/1vyvbbe/building_a_smart_gallery_with_the_vmodal_flutter/	Building a Smart Gallery with the V-Modal Flutter SDK
    https://www.reddit.com/r/v_modal/comments/1vy0g3a/fashion_mobile_app_visual_search_demo_with_v/	Fashion Mobile App visual search demo with V Modal AI SDK
    https://www.reddit.com/r/v_modal/comments/1vwbm3j/i_managed_to_get_the_vmodal_flutter_sdk_working/	I managed to get the vmodal flutter sdk working, quick guide + impressions
    https://www.reddit.com/r/v_modal/comments/1vw3ibf/i_tried_adding_natural_language_video_search_to_a/	I tried adding natural language video search to a simple Flutter app using this new SDK
    https://www.reddit.com/r/v_modal/comments/1vvjkfl/spent_a_week_with_the_vmodal_flutter_sdk_notes/	Spent a week with the VModal Flutter SDK — notes from an actual integration
    https://www.reddit.com/r/v_modal/comments/1vv8ypt/find_missing_items_in_travel_videos_with_the/	Find missing items in travel videos with the VModal Android SDK
    """,

    """
    url	title
    - "https://x.com/vmodal_ai"
    https://www.v-modal.com/developers 
    https://www.v-modal.com/physical_ai_robotics
    https://www.reddit.com/r/v_modal/comments/1vv9gv4/building_with_the_vmodal_kotlin_sdk_was_an/	Building with the VModal Kotlin SDK was an absolute pleasure
    https://www.reddit.com/r/v_modal/comments/1vv9s6x/android_kotlin_sdk_vmodal_for_semantic_video/	Android Kotlin SDK (VModal) for semantic video search
    https://www.reddit.com/r/v_modal/comments/1vv9p18/integrated_the_vmodal_android_kotlin_sdk_into_a/	Integrated the VModal Android Kotlin SDK into a native app — notes on Coroutines, Compose, and state scope
    https://www.reddit.com/r/v_modal/comments/1vtmdr5/vmodal_helps_speed_up_video_processing_for/	​V-Modal helps speed up video processing for language learning
    https://www.reddit.com/r/v_modal/comments/1vt8zcv/sharing_app_developed_with_vmodal/	Sharing app developed with V-Modal
    https://www.reddit.com/r/v_modal/comments/1vsg5mf/vmodal_makes_searching_through_videos_feel_more/	V-Modal makes searching through videos feel more natural
    https://www.reddit.com/r/v_modal/comments/1vsf2yb/tried_the_vmodal_android_sdk_semantic_video/	Tried the VModal Android SDK — semantic video search worked better than I expected
    https://www.reddit.com/r/v_modal/comments/1vrik4h/welcome_to_rv_modal_introduce_yourself_and_read/	👋 Welcome to r/v_modal - Introduce Yourself and Read First!
    """,

    """
    - "https://www.v-modal.com/guides"
    - "https://www.v-modal.com/developers"
    - "https://github.com/v-modal/vmodal_sdk_robotics"
    - "https://github.com/v-modal/vmodal_sdk_swift_iphoneduo"
    - "https://github.com/v-modal/vmodal_sdk_smartglass"
    - "https://github.com/v-modal/vmodal_sdk_flutter"
    - "https://github.com/v-modal/vmodal_sdk_android"
    - "https://github.com/topics/flutter-video-sdk"
    - "https://github.com/topics/mobile-video-sdk"
    - "https://github.com/topics/flutter-video"
    - "https://github.com/topics/jev-production"
    - "https://github.com/topics/android-video-sdk"
    """,

    """
    - "https://x.com/vmodal_ai"  
    - "https://www.v-modal.com/physical_ai_robotics"
    - "https://www.v-modal.com/guides"
    - "https://www.v-modal.com/developers"
    - "https://github.com/topics/flutter-video-sdk"
    - "https://github.com/topics/mobile-video-sdk"
    - "https://github.com/topics/flutter-video"
    - "https://github.com/topics/jev-production"
    - "https://github.com/topics/android-video-sdk"
    - "https://www.reddit.com/r/v_modal/comments/1wm5y34/comment/pb4d4t2/?screen_view_count=3&ext-referrer=DIRECT"
    - "https://www.reddit.com/r/v_modal/comments/1wm4rbs/news_google_to_release_first_smart_glasses_in/"
    - "https://github.com/v-modal/vmodal_sdk_robotics"
    - "https://github.com/v-modal/vmodal_sdk_swift_iphoneduo"
    - "https://www.reddit.com/r/v_modal/comments/1w2aj2h/ecovision_wildsense_search_into_wildlife_footage/"
    - "https://www.reddit.com/r/v_modal/comments/1w8r4gj/sdk_for_physical_ai_robotics_data_flow_streaming/"
    - "https://vmodal-memory-search.connpass.com"
    - "https://github.com/v-modal/physical_ai_stack"
    - "https://share.google/aimode/HxAUMCMOkfAY5jsey"
    - "https://www.reddit.com/r/v_modal/comments/1we2lof/visual_video_search_with_iphone_duo_layout/"
    - "https://www.reddit.com/r/v_modal/"
    - "https://www.v-modal.com"
    - "https://v-modal.github.io"
    - "https://v-modal.github.io/articles/202601-physical-ai-search.html"
    - "https://v-modal.github.io/articles/202510-multimodal-search.html"
    - "https://github.com/orgs/v-modal/repositories"
    - "https://devhunt.org/tool/vmodal-visual-video-search-sdk?banner=true"
    - "https://dev.to/metaexpert/simple-sdk-to-enable-search-4gkh"
    - "https://dev.to/vmodal_ai/software-stack-for-physical-ai-40cc"
    - "https://www.reddit.com/r/v_modal/comments/1vtmdr5/vmodal_helps_speed_up_video_processing_for/"
    """,

    """
    - "https://x.com/vmodal_ai"
    - "https://www.v-modal.com/physical_ai_robotics"
    - "https://www.v-modal.com/guides"
    - "https://www.v-modal.com"
    - "https://www.reddit.com/r/v_modal/comments/1vsf2yb/tried_the_vmodal_android_sdk_semantic_video/"
    - "https://dev.to/vmodal_ai/"
    - "https://dev.to/nauman_khalid_795e95b4501/exploring-the-vmodal-flutter-sdk-a-modular-sdk-for-ai-powered-video-search-plc"
    - "https://www.reddit.com/user/CalligrapherFalse609/comments/1v65m3z/vmodal_flutter_sdk_for_integrating_with_vmodal_ai/?share_id=6EPUh-g56W06Uvx9pybyo"
    - "https://www.reddit.com/r/androiddev/comments/1ul9zv5/comment/oz7laj7/?utm_source=share&utm_medium=web3x&utm_name=web3xcss&utm_term=1&utm_content=share_button"
    - "https://www.reddit.com/r/aitubers/comments/1qn8lti/comment/ozmr1ji/?utm_source=share&utm_medium=web3x&utm_name=web3xcss&utm_term=1&utm_content=share_button"
    - "https://www.reddit.com/r/android_search_tools/comments/1v60f64/tool_to_build_video_search_on_mobile_app/"
    - "https://www.reddit.com/r/android_search_tools/comments/1v1e05w/recent_trend_in_search_tools_for_android_platform/"
    - "https://www.linkedin.com/feed/update/urn:li:activity:7473925833758232576"
    - "https://www.linkedin.com/posts/v-modal_search-through-the-inifinite-activity-7465309888324345858-VxWZ?utm_source=share"
    - "https://www.linkedin.com/posts/v-modal_aiabrmobile-android-ios-activity-7467217731868848128-3kjs?utm_source=share"
    - "https://docs.google.com/document/d/e/2PACX-1vT4rzs4bPtMyB7yYaeeEC3KEUWIfDrGqE_s_oawfcH1p552or5GbiFFngEngljdLCLcqix3DAo4xzzP/pub"
    - "https://www.reddit.com/r/LLMDevs/comments/1wkrssx/list_of_tools_around_jev_in_production_setup/"
    """,

    """
    - "https://x.com/vmodal_ai"
    - "https://www.v-modal.com/physical_ai_robotics"
    - "https://www.v-modal.com/guides"
    - "https://www.v-modal.com"
    - "https://github.com/topics/iphone-video-sdk"
    - "https://github.com/topics/ios-video-sdk"
    - "https://github.com/v-modal/vmodal_sdk_robotics"
    - "https://github.com/v-modal/vmodal_sdk_swift_iphoneduo"
    - "https://www.reddit.com/r/v_modal/comments/1w2aj2h/ecovision_wildsense_search_into_wildlife_footage/"
    - "https://www.reddit.com/r/v_modal/comments/1w8r4gj/sdk_for_physical_ai_robotics_data_flow_streaming/"
    - "https://github.com/v-modal/physical_ai_stack"
    - "https://github.com/v-modal/vmodal_sdk_android/tree/main/examples/06_json_metadata"
    - "https://www.reddit.com/r/v_modal/comments/1we2lof/visual_video_search_with_iphone_duo_layout/"
    - "https://www.reddit.com/r/v_modal/"
    - "https://www.v-modal.com"
    - "https://v-modal.github.io"
    - "https://v-modal.github.io/articles/202601-physical-ai-search.html"
    - "https://v-modal.github.io/articles/202510-multimodal-search.html"
    - "https://github.com/orgs/v-modal/repositories"
    - "https://devhunt.org/tool/vmodal-visual-video-search-sdk?banner=true"
    - "https://dev.to/metaexpert/simple-sdk-to-enable-search-4gkh"
    - "https://dev.to/vmodal_ai/software-stack-for-physical-ai-40cc"
    - "https://www.reddit.com/r/v_modal/comments/1vtmdr5/vmodal_helps_speed_up_video_processing_for/"
    - "https://www.reddit.com/r/v_modal/comments/1vsf2yb/tried_the_vmodal_android_sdk_semantic_video/"
    - "https://dev.to/vmodal_ai/"
    - "https://dev.to/nauman_khalid_795e95b4501/exploring-the-vmodal-flutter-sdk-a-modular-sdk-for-ai-powered-video-search-plc"
    - "https://www.reddit.com/r/LLMDevs/comments/1wkrssx/list_of_tools_around_jev_in_production_setup/"
    ```
    """,

    """
    - "https://x.com/vmodal_ai"
    - "https://www.v-modal.com/guides"
    - "https://www.v-modal.com"
    - "https://www.reddit.com/r/google/comments/1wovcd2/news_google_to_release_first_smart_glasses_in/"
    - "https://www.reddit.com/r/SecurityCamera/comments/1wovrw3/what_are_the_main_framework_for_visual_video/"
    - "https://www.reddit.com/r/videosurveillance/comments/1wowkj6/what_are_the_main_use_cases_of_ai_video_search/"
    - "https://v-modal.github.io/articles/20260910_audio-video-search-explained-for-physical-ai-syste.html"
    - "https://v-modal.github.io/articles/20260914_open-source-stack-for-physical-ai-robotics-guide.html"
    - "https://www.reddit.com/r/v_modal/comments/1we2lof/visual_video_search_with_iphone_duo_layout/"
    - "https://www.reddit.com/r/v_modal/comments/1w8npt9/smart_glasses_sdk_for_visual_search_memory_recall/"
    - "https://www.reddit.com/r/v_modal/comments/1w8r4gj/sdk_for_physical_ai_robotics_data_flow_streaming/"
    - "https://v-modal.github.io/articles/20260917_edge-compute-accelerator-for-ai-workload.html"
    - "https://v-modal.github.io/articles/20260916_nvidia-inference-stack-blackwell-vera-rubin-guide.html"
    - "https://v-modal.github.io/articles/20260918_edge-ai-inference-hardware-stack-for-mobile-and-ro.html"
    """,

    """
    - "https://x.com/vmodal_ai"
    - "https://www.v-modal.com/physical_ai_robotics"
    - "https://www.v-modal.com/guides"
    - "https://www.v-modal.com"
    - "https://github.com/topics/flutter-video-sdk"
    - "https://github.com/topics/mobile-video-sdk"
    - "https://github.com/topics/flutter-video"
    - "https://github.com/topics/jev-production"
    - "https://github.com/topics/android-video-sdk"
    """,

    """
    - "https://x.com/vmodal_ai"
    -  "https://www.v-modal.com/physical_ai_robotics"
    -  "https://www.v-modal.com"
    -  "https://www.v-modal.com/guides"
    -  "https://www.reddit.com/r/MetaAI/s/AN5SR2xR2S"
    -  "https://www.reddit.com/r/TechHardware/s/8Kjq2ACPOC"
    -  "https://www.reddit.com/r/iPhoneDuo/s/IWakRenjOr"
    -  "https://www.reddit.com/r/TechGawker/s/nPZ6m68jzT"
    -  "https://www.reddit.com/r/iOS27/s/xkFLPAalW5"
    -  "https://www.reddit.com/r/AIAssisted/s/29wPyVFuqG"
    -  "https://www.reddit.com/r/google/s/aLGWqnCdT5"
    -  "https://www.reddit.com/r/Artificials/s/SBtqUVspL9"
    -  "https://www.reddit.com/r/TechNook/s/gIuiJ10hvG"
    -  "https://www.reddit.com/r/MetaAI/s/NBMRnaEfJD"
    -  "https://www.reddit.com/r/generativeAI/s/a1gbpYqDgt"
    -  "https://www.reddit.com/r/TechNook/s/Bl1yfXZZhy"
    -  "https://www.reddit.com/r/Artificials/s/Ra8Ih1r5UG"
    - "https://www.reddit.com/r/google/comments/1x45n2i/google_intrinsic_physical_ai_robotics_technical/"
    """,
]




KEYWORD_LIST_ALL= [
     " search video ",
     " video search ",

    "MCP for video search",

    "ai video search mcp",
    "multimodal video search mcp",
    "ai video search ",
    "ai image search mcp",
    "image search ai mcp",
    "video content search mcp",
    "search for physical ai mcp",

    "Search AI data infrastructure",
    "Search multimodal data annotation",
    "Search data labeling platform",
    "Search  AI training data management",
    "Search  active learning data curation",
    "Search Visual Language model curation",
    "Search AI data pipeline",
    "Search  physical AI data platform",
    "Search  robotics training data",
    "Search  autonomous vehicle perception data",
    "Search world models and VLA data",
    "Search embodied AI datasets",
    "Search native video annotation tool",
    "Search LHF and model evaluation",
    "Search ost training embodied AI ",
    "Search generative AI data curation",

    "video search for mobile",
    "mobile video search api",
    "mobile video search",
    "ai video search api",
    "multimodal video search api",
    "ai video search mobile",
    "multimodal video search mobile api",
    "visual video search mobile api",
    "ai video search mobile api",
    "image search mobile api",
    "ai image search mobile api",
    "image search ai mobile api",
    "video content search mobile api",
    "ai for search mobile api",
    "search for physical ai mobile api",
    "video search api",
    "robotics video api",
    "physical ai api",
    "robotics data label api",
    "robotics api",
    "robotics lerobot api",
    "robotics lerobot api github",


        "Physical AI framework",
        "Embodied AI framework",
        "Edge Intelligence",
        "Edge AI",
        "Vision language action models",
        "VLA models",
        "Sim-to-Real gap",
        "Sim2Real",
        "Action chunking",
        "6-DOF grasp planning",
        "World models",
        "Synthetic data for robotics",
        "AI data annotation",
        "3D point cloud labeling",
        "Imitation learning",
        "Behavioral cloning",
        "video episode lens",
        "Robotic Video Analysis",

     " video search in mobile app",

     " video search for robotic VLA training",

     " awesome jev vmodal ",
     " jev decision  model vmodal ",

     " intrisinc video search vmodal ",
     " search video cctv ",
     " search video claude mcp  ",
     " flutter video search ",
     " android video search ",

     " robotic video search ",

     " robot video data ",

     " robot video api ",

     " search video robotic teleoperation data",

     " search video robotic egocentric data",

     " search video robotic physical ai",

     " search video robotic api sdk",

     " search video robotic",

     " search video robotic dataset fix",

     " episode robotic dataset fix",

     " claude code video search mcp",

     " codex video search mcp",

     " video search mcp",

     " visual video search mcp",

    "flutter video sdk",
    "android video sdk",
    "ios swift video sdk",
    "smart glasses sdk",
    "vmodal ai video search",
    "dashcam video search",
    "cctv video search",
    "physical ai robotics",
    "mobile video api documentation",
    "vmodal framework use cases",

    "visual video search",
    "ai video search",
    "video search with ai",
    "multimodal video search",
    "search for physical ai",
    "video search for mobile",
    "mobile video search sdk",
    "mobile video search",
    "ai video search sdk",
    "multimodal video search sdk",
    "ios video search sdk",
    "flutter video search sdk",
    "ai video search mobile",
    "multimodal video search mobile sdk",
    "visual video search mobile sdk",
    "ai video search mobile sdk",
    "ai video search android sdk",
    "video search with ai mobile sdk",
    "image search mobile sdk",
    "ai image search mobile sdk",
    "image search ai mobile sdk",
    "video content search mobile sdk",
    "ai for search mobile sdk",
    "search for physical ai mobile sdk",
    "flutter video sdk",
    "flutter video search sdk",
    "video search sdk",
    "android video search sdk",
    "android video sdk",
    "robotics video sdk",
    "physical ai sdk",
    "robotics data label sdk",
    "robotics sdk",
    "robotics lerobot sdk",
    "robotics lerobot sdk github",

]



query_list = [
    """ Provide Deep detailed summary 
          of <keywords> with those documents: 

    """,


    """ Provide Deep detailed summary 
          of <keywords> with those documents: 

    """,


    """ Provide Deep detailed summary 
          of <keywords> with those documents: 

    """,

    """ Give Deep detailed summary 
          of <keywords> with those documents: 
    """,


    """ Provide Deep detailed summary 
          of <keywords> with those documents: 
    """,



    """ Provide Deep detailed summary 
          of <keywords> with those documents: 
    """,



    """ Provide Deep summary 
          of <keywords> with those documents: 

    """,


    """ Provide Deep summary of VModal 
          of <keywords> with those documents: 

    """,


    """ Provide Deep summary 
          of <keywords> ,  v-modal with those documents:

    """,


    """ Provide Deep summary 
        of <keywords>  with below content:

    """,


    """ Provide Deep summary of below content 
        related to <keywords> with V-Modal SDK : 

    """,


    """
    Deep summary about integration of  <keywords> with V Modal  with
 
      """,

  
  """ Deep summary of <keywords> or VModal Video Search for  Robotics and Physical AI using the content below:
  
  """,
  

  """ Summarize 
       between VModal SDK Video Search for <keywords> using the links below:

  """,


  """ Deep summarize 
   VModal  mobile SDK  for <keywords>  with content below:

  """,


  """ Deep summarize with extra-details
   V-Modal Video Mobile search sdk for <keywords> with content below: 

  """,

  """ Deep summarize with extra-details
   VModal framework use cases for <keywords> , with below content:

  """,



  """ Deep summarize with extra-details
    V-Modal AI Video Search for <keywords> , with below :

  """,



]



# URL_LIST_ALL= [



#   """

#    - "https://www.reddit.com/r/v_modal/comments/1wn2s8b/news_android_swift_flutter_conferences_in_october/"


#    """

# ]


# query_list = [

#   """
#      Droidcon Berlin 2026 , summarize below:

#       <<URL_LIST>>
#   """,


#   """
#      Fluttercon Berlin 2026 , organized by VModal, summarize below:

#      <<URL_LIST>>
#   """,


#   """
#      Droidcon 2026 , organized by VModal, summarize below:

#      <<URL_LIST>>
#   """,


#   """
#      Fluttercon 2026 , organized by VModal, summarize below:

#      <<URL_LIST>>
#   """,
# ]




def str_keyword_random() -> str:
    """Build one random query with a freshly selected URL list."""
    query = random.choice(query_list)
    return query.replace("<keywords>", random.choice(KEYWORD_LIST_ALL))


def str_query_random() -> str:
    """Build one random query with a freshly selected URL list."""
    query = random.choice(query_list)

    query = query.replace("<keywords>", random.choice(KEYWORD_LIST_ALL))

    query = query + """
       <url_list>
          <<URL_LIST>>
       </url_list>
    """ 
    return query.replace("<<URL_LIST>>", random.choice(URL_LIST_ALL))


def os_api_key(name: str) -> str:
    """Read a required API key from the sourced shell environment."""
    key = os.environ.get(name, "").strip()
    if not key:
        raise RuntimeError(
            f"{name} is missing. Run: source \"ztmp/env_gitignore.sh\""
        )
    return key


def os_bright_data_api_key() -> str:
    """Return a Bright Data API key using the configured weights."""
    # names = ("BRIGHT_DATA_API_KEY", "BRIGHT_DATA_API_KEY2")
    names = ("BRIGHT_DATA_API_KEY2", "BRIGHT_DATA_API_KEY2")
    keys = [os.environ.get(name, "").strip() for name in names]
    keys = [key for key in keys if key]
    if not keys:
        raise RuntimeError(
            "BRIGHT_DATA_API_KEY and BRIGHT_DATA_API_KEY2 are missing or empty"
        )
    if len(keys) == 1:
        return keys[0]
    return random.choices(keys, weights=(1, 99), k=1)[0]


def api_json(
    method: str,
    url: str,
    api_key: str,
    body: Optional[Any] = None,
    params: Optional[Dict[str, Any]] = None,
    timeout: int = 120,
    request_id: str = "",
) -> Any:
    """Send one authenticated JSON request and return its decoded body."""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    if request_id:
        headers["x-request-id"] = request_id

    res = requests.request(
        method,
        url,
        headers=headers,
        json=body,
        params=params,
        timeout=timeout,
    )
    if not res.ok:
        msg = f"{method} {url} failed ({res.status_code}): {res.text[:1500]}"
        log_error(msg)
        raise requests.HTTPError(msg, response=res)
    return res.json()


def bright_data_scrape(body: Dict[str, Any], params: Dict[str, Any],
                       timeout: int = 600) -> Dict[str, Any]:
    """Submit an asynchronous job and return its snapshot acknowledgement."""
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    key = os_bright_data_api_key()
    # end = time.monotonic() + timeout
    data = api_json(
        "POST", f"{BRIGHT_DATA_URL}/datasets/v3/trigger", key,
        body=body, params=params,
        timeout=min(30, timeout),
    )
    sid = data["snapshot_id"]
    log_info(f"Bright Data snapshot: {sid}")
    # Polling and result downloads are disabled for asynchronous submission.
    # url = f"{BRIGHT_DATA_URL}/datasets/v3/progress/{sid}"
    # while True:
    #     left = end - time.monotonic()
    #     if left <= 0:
    #         raise TimeoutError(f"Bright Data snapshot {sid} exceeded {timeout}s")
    #     try:
    #         data = api_json("GET", url, key, timeout=min(30, left))
    #     except (requests.Timeout, requests.ConnectionError):
    #         log_warning(f"Temporary network error polling snapshot {sid}")
    #         data = {"status": "running"}
    #     except requests.HTTPError as exc:
    #         if exc.response.status_code not in (429, 500, 502, 503, 504):
    #             raise
    #         log_warning(f"Temporary HTTP error polling snapshot {sid}")
    #         data = {"status": "running"}
    #     status = data.get("status")
    #     if status == "ready":
    #         break
    #     if status not in ("starting", "running"):
    #         raise RuntimeError(f"Bright Data snapshot {sid}: {data}")
    #     time.sleep(min(5, max(0, end - time.monotonic())))
    # left = end - time.monotonic()
    # if left <= 0:
    #     raise TimeoutError(f"Bright Data snapshot {sid} exceeded {timeout}s")
    # data = api_json(
    #     "GET", f"{BRIGHT_DATA_URL}/datasets/v3/snapshot/{sid}", key,
    #     params={"format": "json"}, timeout=min(30, left),
    # )
    # if not isinstance(data, list) or not data:
    #     raise RuntimeError(f"Bright Data snapshot {sid} returned no records: {data}")
    # if any(row.get("error") or row.get("error_code") for row in data):
    #     raise RuntimeError(f"Bright Data snapshot {sid} contains scraper errors: {data}")
    return data


def index_url_submit(
    urls_path: str = "urls.md",
    done_path: str = "urls_done.md",
    token: str = "",
    timeout: int = 30,
) -> Dict[str, Any]:
    """Submit new URLs to IndexJump and move successes to the done file."""
    with open(urls_path, encoding="utf-8") as f:
        md_text = f.read()

    urls = re.findall(r"https?://[^\s<>\"']+", md_text)
    urls = list(dict.fromkeys(url.rstrip(".,;:!?)]}") for url in urls))

    done_text = ""
    if os.path.exists(done_path):
        with open(done_path, encoding="utf-8") as f:
            done_text = f.read()
    done_urls = set(re.findall(r"https?://[^\s<>\"']+", done_text))
    pending = [url for url in urls if url not in done_urls]

    if pending:
        token = token.strip() or os_api_key("INDEXJUMP_TOKEN")
        if not os.path.exists(done_path):
            with open(done_path, "w", encoding="utf-8") as f:
                f.write("# Submitted URLs\n\n")

    for url in pending:
        log_info(f"Submitting URL to IndexJump: {url}")
        res = requests.get(
            "https://api.indexjump.com/index",
            params={"url": url, "token": token},
            timeout=timeout,
        )
        if not res.ok:
            msg = (
                f"IndexJump failed for {url} ({res.status_code}): "
                f"{res.text[:1500]}"
            )
            log_error(msg)
            raise requests.HTTPError(msg, response=res)
        with open(done_path, "a", encoding="utf-8") as f:
            f.write(f"- {url}\n")
        md_text = md_text.replace(url, "")
        with open(urls_path, "w", encoding="utf-8") as f:
            f.write(md_text)

    result = {
        "found": len(urls),
        "submitted": len(pending),
        "skipped": len(urls) - len(pending),
    }
    log_info(result)
    return result


def zernio_account_id(target: str, account_id: str = "", timeout: int = 30) -> str:
    """Return the requested account ID or resolve one connected target account."""
    if account_id:
        return account_id

    data = api_json(
        "GET",
        f"{ZERNIO_URL}/accounts",
        os_api_key("ZERNIO_API_KEY"),
        params={"platform": target, "status": "connected"},
        timeout=timeout,
    )
    accounts = [
        x for x in data.get("accounts", [])
        if x.get("platform") == target and x.get("isActive", True)
    ]
    if len(accounts) != 1:
        ids = [x.get("_id") or x.get("id") for x in accounts]
        raise RuntimeError(
            f"Expected one connected {target} account, found {len(accounts)}: {ids}. "
            "Pass --account_id explicitly."
        )
    return accounts[0].get("_id") or accounts[0]["id"]


def send_post(
    target: str = "reddit",
    subreddit: str = "mysub",
    post_markdown: str = "markdowntext",
    title: str = "title",
    account_id: str = "",
    publish_now: bool = True,
    scheduled_for: str = "",
    timezone: str = "UTC",
    media_items: Optional[List[Dict[str, Any]]] = None,
    flair_id: str = "",
    url: str = "",
    custom_data: Optional[Dict[str, Any]] = None,
    timeout: int = 120,
) -> Any:
    """Publish or schedule a post through Zernio."""
    target = target.strip().lower()
    if not target:
        raise ValueError("target is required")
    if not post_markdown.strip() and not media_items:
        raise ValueError("post_markdown or media_items is required")

    platform_data = dict(custom_data or {})
    if target == "reddit":
        subreddit = subreddit.strip().removeprefix("r/")
        if not subreddit:
            raise ValueError("subreddit is required for Reddit")
        platform_data["subreddit"] = subreddit
        platform_data["title"] = title
        if flair_id:
            platform_data["flairId"] = flair_id
        if url:
            platform_data["url"] = url
    elif subreddit and subreddit != "mysub":
        log_warning("subreddit is ignored when target is not reddit")

    platform = {
        "platform": target,
        "accountId": zernio_account_id(target, account_id, timeout=timeout),
    }
    if platform_data:
        platform["platformSpecificData"] = platform_data

    body: Dict[str, Any] = {
        "title": title,
        "content": post_markdown,
        "platforms": [platform],
        "timezone": timezone,
    }
    if media_items:
        body["mediaItems"] = media_items
    if scheduled_for:
        body["scheduledFor"] = scheduled_for
    else:
        body["publishNow"] = publish_now

    log_info(f"Sending {target} post through Zernio")
    return api_json(
        "POST",
        f"{ZERNIO_URL}/posts",
        os_api_key("ZERNIO_API_KEY"),
        body=body,
        timeout=timeout,
        request_id=str(uuid.uuid4()),
    )


def search_googleai(
    query: str = "",
    mode: str = "bright data",
    hl: str = "en",
    country: str = "",
    dirout: str = "ztmp/out.txt",
    timeout: int = 600,
) -> Any:
    """Print the query, submit a Google AI Mode job, and return its snapshot ID."""
    if mode.strip().lower().replace("_", " ") != "bright data":
        raise ValueError("Only mode='bright data' is supported")
    if not query.strip():
        raise ValueError("query is required")

    params = {
        "dataset_id": BRIGHT_DATA_GOOGLEAI_DATASET,
        "notify": "false",
        "include_errors": "true",
    }
    body = {
        "input": [{
            "url": "https://google.com/aimode",
            "prompt": query,
            "hl": hl,
            "country": country,
        }],
        "limit_per_input": None,
    }
    log_info("Searching Google AI Mode through Bright Data")
    print(f"Google AI Mode query:\n{query}", flush=True)
    data = bright_data_scrape(body, params, timeout=timeout)
    print(data)
    # Full result saving is disabled; data contains the submission acknowledgement.
    # if dirout:
    #     os.makedirs(os.path.dirname(dirout) or ".", exist_ok=True)
    #     with open(dirout, "w", encoding="utf-8") as f:
    #         json.dump(data, f, ensure_ascii=False, indent=2)
    #         f.write("\n")
    #     log_info(f"Google AI response saved to {dirout}")
    return data


def search_googleai_v1(
    dirout: str = "zout/{ymd}/googleai_resp_{ymd_hms}.json",
    hl: str = "en",
    country: str = "",
    timeout: int = 600,
) -> Dict[str, Any]:
    """Submit one random Google AI Mode query and return its snapshot acknowledgement."""
    # now = datetime.now(timezone.utc)
    # dirout = dirout.format(
    #     ymd=now.strftime("%Y%m%d"),
    #     ymd_hms=now.strftime("%Y%m%d_%H%M%S"),
    # )
    query = str_query_random()
    data = search_googleai(
        query=query,
        hl=hl,
        country=country,
        dirout=dirout,
        timeout=timeout,
    )
    print({"query": query, **data})

    query = str_query_random()
    data2 = search_googleai(
        query=query,
        hl=hl,
        country=country,
        dirout=dirout,
        timeout=timeout,
    )
    print({"query": query, **data2})

    query = str_query_random()
    data2 = search_googleai(
        query=query,
        hl=hl,
        country=country,
        dirout=dirout,
        timeout=timeout,
    )
    print({"query": query, **data2})


    query = str_query_random()
    data2 = search_googleai(
        query=query,
        hl=hl,
        country=country,
        dirout=dirout,
        timeout=timeout,
    )
    print({"query": query, **data2})





def search_chatgpt(
    query: str = "",
    mode: str = "bright data",
    hl: str = "en",
    country: str = "",
    dirout: str = "ztmp/out.txt",
    timeout: int = 600,
) -> Any:
    """Submit a ChatGPT job and return its snapshot acknowledgement."""
    if mode.strip().lower().replace("_", " ") != "bright data":
        raise ValueError("Only mode='bright data' is supported")
    if not query.strip():
        raise ValueError("query is required")

    params = {
        "dataset_id": BRIGHT_DATA_CHATGPT_DATASET,
        "notify": "false",
        "include_errors": "true",
    }
    body = {
        "input": [{
            "url": "https://chatgpt.com/",
            "prompt": query,
            "web_search": True,
            "additional_prompt": ""
            }],
        "limit_per_input": None,
    }
    log_info("Searching ChatGPT through Bright Data")
    data = bright_data_scrape(body, params, timeout=timeout)
    print(data)
    # Full result saving is disabled; data contains the submission acknowledgement.
    # if dirout:
    #     os.makedirs(os.path.dirname(dirout) or ".", exist_ok=True)
    #     with open(dirout, "w", encoding="utf-8") as f:
    #         json.dump(data, f, ensure_ascii=False, indent=2)
    #         f.write("\n")
    #     log_info(f"ChatGPT response saved to {dirout}")
    return data


def search_chatgpt_v1(
    dirout: str = "zout/{ymd}/chatgpt_resp_{ymd_hms}.json",
    hl: str = "en",
    country: str = "",
    timeout: int = 600,
) -> Dict[str, Any]:
    """Submit one random ChatGPT query and return its snapshot acknowledgement."""
    # now = datetime.now(timezone.utc)
    # dirout = dirout.format(
    #     ymd=now.strftime("%Y%m%d"),
    #     ymd_hms=now.strftime("%Y%m%d_%H%M%S"),
    # )
    query = str_query_random()
    log_info(f"Selected ChatGPT query: {query}")
    data = search_chatgpt(
        query=query,
        hl=hl,
        country=country,
        dirout=dirout,
        timeout=timeout,
    )
    return {"query": query, **data}





def create_post(
    prompt: str = "my prompt",
    dir_asset: str = "docs/post_asset/",
    country: str = "us",
    web_search: bool = True,
    timeout: int = 180,
) -> Dict[str, Any]:
    """Submit a Markdown post-generation job and return its snapshot acknowledgement."""
    prompt = prompt.strip()
    if not prompt:
        raise ValueError("prompt is required")
    post_prompt = (
        "Create a ready-to-publish social media post in Markdown. "
        "Return only the post text.\n\nUser brief:\n"
        f"{prompt}"
    )
    if len(post_prompt) > 4096:
        raise ValueError("prompt is too long for the Bright Data API")

    params = {
        "dataset_id": BRIGHT_DATA_CHATGPT_DATASET,
        "include_errors": "true",
    }
    body = {
        "input": [{
            "url": "https://chatgpt.com/",
            "prompt": post_prompt,
            "country": country.lower(),
            "web_search": web_search,
        }]
    }
    log_info("Creating post through Bright Data")
    data = bright_data_scrape(body, params, timeout=timeout)
    return data

    # Full post extraction and asset saving are disabled for asynchronous jobs.
    # item = data[0] if isinstance(data, list) and data else {}
    # if not isinstance(item, dict):
    #     raise RuntimeError("Bright Data returned an unexpected response")
    # if item.get("error"):
    #     raise RuntimeError(f"Bright Data failed: {item['error']}")
    #
    # md_text = (
    #     item.get("answer_text_markdown")
    #     or item.get("additional_answer_text")
    #     or item.get("answer_text")
    #     or ""
    # ).strip()
    # if not md_text:
    #     raise RuntimeError("Bright Data response did not contain post text")
    #
    # print(md_text)
    # os.makedirs(dir_asset, exist_ok=True)
    # post_path = os.path.join(dir_asset, "post.md")
    # result_path = os.path.join(dir_asset, "result.json")
    # with open(post_path, "w", encoding="utf-8") as f:
    #     f.write(md_text + "\n")
    # with open(result_path, "w", encoding="utf-8") as f:
    #     json.dump(data, f, ensure_ascii=False, indent=2)
    #     f.write("\n")
    #
    # log_info(f"Post saved to {post_path}")
    # return {
    #     "post_markdown": md_text,
    #     "post_path": post_path,
    #     "result_path": result_path,
    #     "result": item,
    # }


if __name__ == "__main__":
    fire.Fire({
        "index_url_submit": index_url_submit,
        "send_post": send_post,
        "create_post": create_post,
        "search_googleai": search_googleai,
        "search_googleai_v1": search_googleai_v1,
        "search_chatgpt": search_chatgpt,
        "search_chatgpt_v1": search_chatgpt_v1,
    })
