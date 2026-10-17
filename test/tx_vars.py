import os

import yaml


version = "0.1"
os.environ["PWD"] = os.getcwd()
print(os.environ["PWD"])
if os.path.exists("./instance_configuration.yaml"):
    with open("./instance_configuration.yaml", "r") as ic:
        cfg = yaml.safe_load(ic)
        version = cfg.get("version")

set_one = {
    "TRANSFORM_INSTANCE_CONTEXT": '{"shell": "html"}',
    "TRANSFORM_NID": "transform-test-reg1-hmd-123456789101",
    "TRANSFORM_INPUT": "input_files1",
    "TRANSFORM_OUTPUT": "output_files1",
    "DEFAULT_LOGO": "https://neuronsphere.io/hubfs/bartleby_assets/NeuronSphereSwoosh.jpg",
    "CONFIDENTIALITY_STATEMENT": """HMD Labs Confidential – This document contains information that is confidential and proprietary. Neither this
document nor the information herein may be reproduced, used, or disclosed to or for the benefit of any third
party without the prior written consent of HMD Labs.""",
    "output_files": ["html/index.html", "html/readme.html", "html/needs.json"],
}

set_two = {
    "TRANSFORM_INSTANCE_CONTEXT": '{"shell": "pdf"}',
    "TRANSFORM_NID": "transform-test-reg1-hmd-123456789101",
    "TRANSFORM_INPUT": "input_files1",
    "TRANSFORM_OUTPUT": "output_files2",
    "CONFIDENTIALITY_STATEMENT": "",
    "DEFAULT_LOGO": "https://neuronsphere.io/hubfs/bartleby_assets/NeuronSphereSwoosh.jpg",
    "output_files": [f"bartleby-test-{version}.pdf", "latex/needs.json"],
}

confidential_pdf_one = {
    "TRANSFORM_INSTANCE_CONTEXT": '{"shell": "pdf"}',
    "TRANSFORM_NID": "transform-test-reg1-hmd-123456789101",
    "TRANSFORM_INPUT": "input_files1",
    "TRANSFORM_OUTPUT": "output_files_pdf_1",
    "CONFIDENTIALITY_STATEMENT": """HMD Labs Test""",
    "DEFAULT_LOGO": "https://neuronsphere.io/hubfs/bartleby_assets/NeuronSphereSwoosh.jpg",
    "output_files": [f"bartleby-test-{version}.pdf"],
}


confidential_pdf_two = {
    "TRANSFORM_INSTANCE_CONTEXT": '{"shell": "pdf"}',
    "TRANSFORM_NID": "transform-test-reg1-hmd-123456789101",
    "TRANSFORM_INPUT": "input_files1",
    "TRANSFORM_OUTPUT": "output_files_pdf_2",
    "DEFAULT_LOGO": "https://neuronsphere.io/hubfs/bartleby_assets/NeuronSphereSwoosh.jpg",
    "CONFIDENTIALITY_STATEMENT": """Test statement""",
    "output_files": [f"bartleby-test-{version}.pdf"],
}

default_cover_image = {
    "TRANSFORM_INSTANCE_CONTEXT": '{"shell": "pdf"}',
    "TRANSFORM_NID": "transform-test-reg1-hmd-123456789101",
    "TRANSFORM_INPUT": "input_files1",
    "TRANSFORM_OUTPUT": "output_files3",
    "DEFAULT_LOGO": "https://neuronsphere.io/hubfs/bartleby_assets/NeuronSphereSwoosh.jpg",
    "CONFIDENTIALITY_STATEMENT": """HMD Labs Confidential – This document contains information that is confidential and proprietary. Neither this
document nor the information herein may be reproduced, used, or disclosed to or for the benefit of any third
party without the prior written consent of HMD Labs.""",
    "output_files": [
        f"bartleby-test-{version}.pdf",
        f"latex/bartleby-test-{version}.tex",
    ],
    "logo_file": "NeuronSphereSwoosh.jpg",
}


default_pdf_cover_image = {
    "TRANSFORM_INSTANCE_CONTEXT": '{"shell": "pdf"}',
    "TRANSFORM_NID": "transform-test-reg1-hmd-123456789101",
    "TRANSFORM_INPUT": "input_files1",
    "TRANSFORM_OUTPUT": "output_files4",
    "CONFIDENTIALITY_STATEMENT": """HMD Labs Confidential – This document contains information that is confidential and proprietary. Neither this
document nor the information herein may be reproduced, used, or disclosed to or for the benefit of any third
party without the prior written consent of HMD Labs.""",
    "DEFAULT_LOGO": "https://www.neuronsphere.io/hs-fs/hubfs/NeuronSphere_Trios.png",
    "output_files": [
        f"bartleby-test-{version}.pdf",
        f"latex/bartleby-test-{version}.tex",
    ],
    "logo_file": "NeuronSphere_Trios.png",
}


html_logo_default = {
    "TRANSFORM_INSTANCE_CONTEXT": '{"shell": "html"}',
    "TRANSFORM_NID": "transform-test-reg1-hmd-123456789101",
    "TRANSFORM_INPUT": "input_files1",
    "TRANSFORM_OUTPUT": "output_files_html_1",
    "DEFAULT_LOGO": "https://neuronsphere.io/hubfs/bartleby_assets/Neuron_Sphere_Logo_RGB_Color.png",
    "CONFIDENTIALITY_STATEMENT": """HMD Labs Confidential – This document contains information that is confidential and proprietary. Neither this
document nor the information herein may be reproduced, used, or disclosed to or for the benefit of any third
party without the prior written consent of HMD Labs.""",
    "output_files": ["html/index.html", "html/readme.html"],
    "logo_file": "Neuron_Sphere_Logo_RGB_Color.png",
}


html_logo_dynamic = {
    "TRANSFORM_INSTANCE_CONTEXT": '{"shell": "html"}',
    "TRANSFORM_NID": "transform-test-reg1-hmd-123456789101",
    "TRANSFORM_INPUT": "input_files1",
    "TRANSFORM_OUTPUT": "output_files_html_2",
    "DEFAULT_LOGO": "https://www.neuronsphere.io/hs-fs/hubfs/NeuronSphere_Trios.png?width=500&height=379&name=NeuronSphere_Trios.png",
    "CONFIDENTIALITY_STATEMENT": """HMD Labs Confidential – This document contains information that is confidential and proprietary. Neither this
document nor the information herein may be reproduced, used, or disclosed to or for the benefit of any third
party without the prior written consent of HMD Labs.""",
    "output_files": ["html/index.html", "html/readme.html"],
    "logo_file": "NeuronSphere_Trios.png",
}

root_doc_change = {
    "TRANSFORM_INSTANCE_CONTEXT": '{"shell": "pdf", "root_doc": "readme"}',
    "TRANSFORM_NID": "transform-test-reg1-hmd-123456789101",
    "TRANSFORM_INPUT": "input_files1",
    "TRANSFORM_OUTPUT": "output_files_root_1",
    "DEFAULT_LOGO": "https://www.neuronsphere.io/hs-fs/hubfs/NeuronSphere_Trios.png?width=500&height=379&name=NeuronSphere_Trios.png",
    "CONFIDENTIALITY_STATEMENT": """HMD Labs Confidential – This document contains information that is confidential and proprietary. Neither this
document nor the information herein may be reproduced, used, or disclosed to or for the benefit of any third
party without the prior written consent of HMD Labs.""",
    "output_files": [f"bartleby-test-{version}.pdf"],
    "logo_file": "NeuronSphere_Trios.png",
}


# The copyright notice is the caller's to set: HMD_DOC_COPYRIGHT replaces the
# footer notice outright rather than substituting a company into a fixed
# "<year>, <company>" shape.
# The notice is a footer, which only the HTML builder renders — Sphinx's LaTeX
# output does not carry the copyright at all.
copyright_override = {
    "TRANSFORM_INSTANCE_CONTEXT": '{"shell": "html"}',
    "TRANSFORM_NID": "transform-test-reg1-hmd-123456789101",
    "TRANSFORM_INPUT": "input_files1",
    "TRANSFORM_OUTPUT": "output_files_copyright",
    "DEFAULT_LOGO": "https://neuronsphere.io/hubfs/bartleby_assets/NeuronSphereSwoosh.jpg",
    "CONFIDENTIALITY_STATEMENT": "",
    "HMD_DOC_COPYRIGHT": "2026 Example Corp, all rights reserved",
    "output_files": ["html/index.html"],
}


# Word and PowerPoint come from pandoc rather than Sphinx, so they are worth
# testing on their own: the failure modes are the theme's furniture leaking in
# and the slides not splitting.
docx_output = {
    "TRANSFORM_INSTANCE_CONTEXT": '{"shell": "docx"}',
    "TRANSFORM_NID": "transform-test-reg1-hmd-123456789101",
    "TRANSFORM_INPUT": "input_files1",
    "TRANSFORM_OUTPUT": "output_files_docx",
    "DEFAULT_LOGO": "https://neuronsphere.io/hubfs/bartleby_assets/NeuronSphereSwoosh.jpg",
    "CONFIDENTIALITY_STATEMENT": "",
    "output_files": [f"bartleby-test-{version}.docx"],
}

pptx_output = {
    "TRANSFORM_INSTANCE_CONTEXT": '{"shell": "pptx"}',
    "TRANSFORM_NID": "transform-test-reg1-hmd-123456789101",
    "TRANSFORM_INPUT": "input_files1",
    "TRANSFORM_OUTPUT": "output_files_pptx",
    "DEFAULT_LOGO": "https://neuronsphere.io/hubfs/bartleby_assets/NeuronSphereSwoosh.jpg",
    "CONFIDENTIALITY_STATEMENT": "",
    "output_files": [f"bartleby-test-{version}.pptx"],
}


# 192.0.2.0/24 is TEST-NET-1, reserved by RFC 5737 and not routable, so the
# connection attempt cannot succeed anywhere — which is the point: the build has
# to give up on its own rather than wait for a network that never answers.
unreachable_logo = {
    "TRANSFORM_INSTANCE_CONTEXT": '{"shell": "html"}',
    "TRANSFORM_NID": "transform-test-reg1-hmd-123456789101",
    "TRANSFORM_INPUT": "input_files1",
    "TRANSFORM_OUTPUT": "output_files_unreachable",
    "DEFAULT_LOGO": "http://192.0.2.1/logo.png",
    "CONFIDENTIALITY_STATEMENT": "",
    "output_files": [],
}


# needs.json is exported by default, so a repository that declares requirements
# gets the machine-readable copy out of the same build that renders them. The
# item it should carry lives on an orphaned fixture page, which keeps it out of
# the rendered document the other suites check.
needs_json_default = {
    "TRANSFORM_INSTANCE_CONTEXT": '{"shell": "html"}',
    "TRANSFORM_NID": "transform-test-reg1-hmd-123456789101",
    "TRANSFORM_INPUT": "input_files1",
    "TRANSFORM_OUTPUT": "output_files_needs",
    "DEFAULT_LOGO": "https://neuronsphere.io/hubfs/bartleby_assets/NeuronSphereSwoosh.jpg",
    "CONFIDENTIALITY_STATEMENT": "",
    "output_files": ["html/needs.json"],
    "need_id": "BARTLEBY_TEST_REQ_001",
}


# NERD036 (hmd-cli-neuronsphere): the ns-architecture directive. Nothing listens
# on port 9 of the container's loopback, so the fetch fails at once and the
# directive must fall back to the cache the docs carry.
architecture_view_cached = {
    "TRANSFORM_INSTANCE_CONTEXT": '{"shell": "html"}',
    "TRANSFORM_NID": "transform-test-reg1-hmd-123456789101",
    "TRANSFORM_INPUT": "input_files_arch_cached",
    "TRANSFORM_OUTPUT": "output_files_arch_cached",
    "DEFAULT_LOGO": "https://neuronsphere.io/hubfs/bartleby_assets/NeuronSphereSwoosh.jpg",
    "CONFIDENTIALITY_STATEMENT": "",
    "HMD_DEPLOYMENT_API_URL": "http://127.0.0.1:9/hmd_ms_deployment",
    "output_files": ["html/index.html"],
}

architecture_view_no_cache = {
    **architecture_view_cached,
    "TRANSFORM_INPUT": "input_files_arch_nocache",
    "TRANSFORM_OUTPUT": "output_files_arch_nocache",
}
