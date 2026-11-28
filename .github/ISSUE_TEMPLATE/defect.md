---
name: Defect report
about: One defect per issue. Assign it to the member who discovered it.
title: ''
labels: ''
assignees: ''

---

name: Defect Report
description: Create a report to help us improve UniPlace
title: "[DEFECT] "
labels: ["bug"]
assignees: []
body:
  - type: markdown
    attributes:
      value: |
        Thanks for taking the time to fill out this defect report!
        
  - type: input
    id: requirement
    attributes:
      label: Requirement Violated
      description: Type the requirement ID here (e.g., APP-04, SEC-02).
      placeholder: ex. APP-04
    validations:
      required: true

  - type: textarea
    id: description
    attributes:
      label: Description
      description: A clear and concise description of what the bug is.
      placeholder: Describe the defect...
    validations:
      required: true

  - type: textarea
    id: steps
    attributes:
      label: Steps to Reproduce
      description: Steps to reproduce the behavior (from a fresh start of the system).
      placeholder: |
        1. Reset the system (./start.sh --reset).
        2. Log in as...
        3. Click on...
        4. See error...
      render: shell
    validations:
      required: true

  - type: textarea
    id: expected
    attributes:
      label: Expected Result
      description: What did you expect to happen?
    validations:
      required: true

  - type: textarea
    id: actual
    attributes:
      label: Actual Result
      description: What actually happened?
    validations:
      required: true

  - type: dropdown
    id: severity
    attributes:
      label: Severity
      description: How severe is this defect?
      options:
        - Critical
        - Major
        - Minor
        - Enhancement
    validations:
      required: true

  - type: dropdown
    id: priority
    attributes:
      label: Priority
      description: How soon should this be fixed?
      options:
        - P1
        - P2
        - P3
    validations:
      required: true

  - type: dropdown
    id: category
    attributes:
      label: Category
      description: What area does this defect affect?
      options:
        - functional
        - integration
        - state
        - performance
        - security
        - ai
        - ui
        - configuration
        - requirements
        - tests
    validations:
      required: true

  - type: textarea
    id: evidence
    attributes:
      label: Evidence
      description: Add screenshots, logs, or failing test names. Drag and drop images here.
    validations:
      required: false

  - type: input
    id: discovered_by
    attributes:
      label: Discovered By
      description: Your name.
    validations:
      required: true

  - type: input
    id: technique
    attributes:
      label: Technique
      description: The technique and level used to find it (e.g., Black-box API testing).
    validations:
      required: true
