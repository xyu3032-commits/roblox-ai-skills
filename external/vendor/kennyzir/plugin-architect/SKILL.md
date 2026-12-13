---
name: plugin-architect
description: Standard methodology for building AI Skills/Plugins (Based on Anthropic Standard)
metadata:
  version: "1.0"
---

> Translated from the original Chinese (MIT, kennyzir).

# 🏗️ Plugin Architect Protocol

This Skill defines the sole standard for building **AI Plugins** in this project. All Skill creation and modification must follow this methodology.

## When This Skill Applies
*   When the user asks to "create a new Skill".
*   When existing Skills need to be refactored to meet standards.
*   When external tools (MCP) or shortcut commands (Slash Commands) need to be added to a Skill.

## Instructions

A complete **Plugin (Skill System)** consists of four core components.

### 1. The Identity (`plugin.json`)
The ID card of the plugin. Defines the unique identifier of the plugin in the system.
*   **Location**: `.agent/.claude-plugin/plugin.json` (Global) or `skill-name/plugin.json` (Local)
*   **Schema**:
    ```json
    {
      "schema_version": "1.0",
      "name": "devil-hunter-nexus-plugin",
      "description": "The cognitive engine and SEO factory for Roblox game sites.",
      "version": "1.0.0",
      "authors": ["Devil Hunter Team"]
    }
    ```

### 2. The Logic (`SKILL.md`)
The chain of thought for the AI. Must include explicit triggers (Contextual Triggers) and structured instructions.

*   **Location**: `.agent/skills/<skill-name>/SKILL.md`
*   **Frontmatter**: Must include `name` and `description`.
*   **Mandatory Sections**:
    1.  `## When This Skill Applies`: Explicit contextual triggers.
        *   *Good*: "When the user asks to analyze SEO metadata."
        *   *Bad*: "Use this for SEO."
    2.  `## Instructions`: Specific operational steps, principles, or code specifications.
    3.  `## Actions` (Optional): References to available tools or scripts.

### 3. The Interface (`commands/`)
The user's quick entry point. Defines explicit invocation commands starting with `/`.

*   **Location**: `.agent/commands/<command-name>.md`
*   **Format**:
    ```markdown
    ---
    description: Audit the current page for SEO compliance
    argument-hint: [url or path]
    active-skills: [nextjs-seo-foundations]
    ---
    
    # /audit-seo
    
    1. Check presence of Metadata (Title, Description).
    2. Validate JSON-LD Schema.
    3. Report missing 'canonical' tags.
    ```

### 4. The Tooling (`.mcp.json`)
Extension of external capabilities. Connects to the real world via the Model Context Protocol.

*   **Location**: `.agent/.mcp.json`
*   **Usage**: If the Skill needs to execute complex scripts (e.g., Python Script, Database Query), an MCP Server must be registered here.

---

## Workflow: How to Build a New Skill

1.  **Define Intent**: Is it a "thinking pattern" (Thinking) or a "specific operation" (Action)?
    *   *Thinking* -> Focus on writing the Instructions in `SKILL.md`.
    *   *Action* -> Focus on writing `commands/` and `scripts/`.

2.  **Create Directory**: `mkdir .agent/skills/<skill-name>`

3.  **Draft SKILL.md**:
    *   Copy metadata template.
    *   Write strict "When This Skill Applies" triggers.
    *   Write verifiable Instructions.

4.  **Register Command (Optional)**:
    *   If user needs frequent access, create `.agent/commands/<skill-shortcut>.md`.

5.  **Validation**:
    *   Ask AI: "Does this skill structure match the `plugin-architect` standard?"
