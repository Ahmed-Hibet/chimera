# Chimera Agent Skills

## Overview

This directory defines the runtime capabilities (skills) available to Chimera agents. Skills are atomic, reusable capabilities that agents use during task execution. Each skill defines a clear interface contract (input/output schemas) that enables predictable, testable agent behavior.

**Important**: Skills are runtime capabilities used by agents (Planner, Worker, Judge), NOT developer tools. Developer tools are documented in `research/tooling_strategy.md`.

---

## Skill Definition Structure

Each skill must define:

- **Skill Name**: Unique identifier for the skill
- **Purpose**: What the skill accomplishes
- **Input Schema**: JSON schema defining required and optional inputs
- **Output Schema**: JSON schema defining the structure of outputs
- **Failure Modes**: Possible failure scenarios and how they are handled
- **Agent Role**: Which agent type(s) use this skill (Planner, Worker, Judge)

---

## Core Skills

### 1. skill_fetch_trends

**Purpose**: Discovers trending topics relevant to the target audience using semantic search and external trend APIs. This skill enables the system to identify timely, engaging content opportunities.

**Agent Role**: Worker (Trend Research Worker)

**Input Schema**:
```json
{
  "type": "object",
  "required": ["persona_id", "topic_domain"],
  "properties": {
    "persona_id": {
      "type": "string",
      "format": "uuid",
      "description": "UUID of the persona defining target audience and topic boundaries"
    },
    "topic_domain": {
      "type": "string",
      "enum": ["technology", "entertainment", "lifestyle", "business", "education", "general"],
      "description": "Primary domain for trend discovery"
    },
    "max_results": {
      "type": "integer",
      "minimum": 1,
      "maximum": 50,
      "default": 10,
      "description": "Maximum number of trends to return"
    },
    "min_relevance_score": {
      "type": "number",
      "minimum": 0.0,
      "maximum": 1.0,
      "default": 0.7,
      "description": "Minimum relevance score threshold for trends"
    },
    "time_range": {
      "type": "string",
      "enum": ["1h", "24h", "7d", "30d"],
      "default": "24h",
      "description": "Time window for trend discovery"
    },
    "exclude_topics": {
      "type": "array",
      "items": {
        "type": "string"
      },
      "default": [],
      "description": "List of topics to exclude from results"
    },
    "context": {
      "type": "object",
      "description": "Additional context for trend discovery",
      "properties": {
        "previous_trends": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "description": "Previously discovered trends to avoid duplicates"
        },
        "platform_preferences": {
          "type": "array",
          "items": {
            "type": "string",
            "enum": ["youtube", "tiktok", "twitter", "instagram"]
          },
          "description": "Platforms to prioritize for trend discovery"
        }
      }
    }
  }
}
```

**Output Schema**:
```json
{
  "type": "object",
  "required": ["trends", "metadata"],
  "properties": {
    "trends": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["trend_id", "topic", "relevance_score", "discovered_at"],
        "properties": {
          "trend_id": {
            "type": "string",
            "format": "uuid",
            "description": "Unique identifier for this trend"
          },
          "topic": {
            "type": "string",
            "description": "The trending topic title"
          },
          "description": {
            "type": "string",
            "description": "Detailed description of the trend"
          },
          "relevance_score": {
            "type": "number",
            "minimum": 0.0,
            "maximum": 1.0,
            "description": "Relevance score for the persona and domain"
          },
          "source": {
            "type": "string",
            "description": "Source of the trend (e.g., 'twitter_api', 'google_trends')"
          },
          "discovered_at": {
            "type": "string",
            "format": "date-time",
            "description": "ISO 8601 timestamp when trend was discovered"
          },
          "engagement_metrics": {
            "type": "object",
            "properties": {
              "mentions": {
                "type": "integer",
                "description": "Number of mentions across platforms"
              },
              "growth_rate": {
                "type": "number",
                "description": "Rate of growth in mentions over time"
              },
              "platform_breakdown": {
                "type": "object",
                "additionalProperties": {
                  "type": "integer"
                },
                "description": "Mentions per platform"
              }
            }
          },
          "metadata": {
            "type": "object",
            "description": "Additional trend metadata",
            "additionalProperties": true
          }
        }
      }
    },
    "metadata": {
      "type": "object",
      "required": ["execution_time_ms", "sources_queried", "total_candidates"],
      "properties": {
        "execution_time_ms": {
          "type": "integer",
          "description": "Time taken to execute skill in milliseconds"
        },
        "sources_queried": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "description": "List of trend sources that were queried"
        },
        "total_candidates": {
          "type": "integer",
          "description": "Total number of trend candidates before filtering"
        },
        "filtered_count": {
          "type": "integer",
          "description": "Number of trends filtered out by relevance threshold"
        }
      }
    }
  }
}
```

**Failure Modes**:

1. **No Trends Found**
   - **Condition**: No trends meet the relevance threshold or time range criteria
   - **Output**: Returns empty `trends` array with metadata indicating no results
   - **Handling**: Planner may adjust parameters (lower threshold, expand time range) or select alternative topic domain

2. **External API Failure**
   - **Condition**: Trend source APIs (Twitter, Google Trends, etc.) are unavailable or return errors
   - **Output**: Returns partial results from available sources, with error details in metadata
   - **Handling**: Worker retries with exponential backoff, or Planner replans with alternative sources

3. **Semantic Search Failure**
   - **Condition**: Weaviate vector database is unavailable or query fails
   - **Output**: Returns error response with failure type
   - **Handling**: Worker retries, or falls back to keyword-based search if available

4. **Invalid Input Parameters**
   - **Condition**: Input schema validation fails (e.g., invalid persona_id, out-of-range values)
   - **Output**: Returns validation error with specific field violations
   - **Handling**: Worker rejects task and reports to Planner for correction

5. **Timeout**
   - **Condition**: Skill execution exceeds maximum allowed time (e.g., 60 seconds)
   - **Output**: Returns timeout error
   - **Handling**: Worker reports timeout to Planner, which may retry with reduced scope

---

### 2. skill_generate_video

**Purpose**: Produces video content from a script, incorporating persona visual identity, platform-specific requirements, and brand guidelines. This skill transforms text scripts into engaging video media.

**Agent Role**: Worker (Media Generation Worker)

**Input Schema**:
```json
{
  "type": "object",
  "required": ["script_id", "persona_id", "platform"],
  "properties": {
    "script_id": {
      "type": "string",
      "format": "uuid",
      "description": "UUID of the approved script to generate video from"
    },
    "persona_id": {
      "type": "string",
      "format": "uuid",
      "description": "UUID of the persona defining visual identity and brand guidelines"
    },
    "platform": {
      "type": "string",
      "enum": ["youtube", "tiktok", "twitter", "instagram"],
      "description": "Target platform for video generation"
    },
    "video_spec": {
      "type": "object",
      "description": "Platform-specific video requirements",
      "properties": {
        "duration_seconds": {
          "type": "integer",
          "minimum": 1,
          "description": "Target duration in seconds (platform-specific limits apply)"
        },
        "resolution": {
          "type": "string",
          "enum": ["720p", "1080p", "4k"],
          "default": "1080p",
          "description": "Video resolution"
        },
        "aspect_ratio": {
          "type": "string",
          "enum": ["16:9", "9:16", "1:1", "4:5"],
          "description": "Aspect ratio (platform-specific)"
        },
        "format": {
          "type": "string",
          "enum": ["mp4", "mov", "webm"],
          "default": "mp4",
          "description": "Video file format"
        },
        "frame_rate": {
          "type": "integer",
          "enum": [24, 30, 60],
          "default": 30,
          "description": "Frames per second"
        }
      }
    },
    "style_preferences": {
      "type": "object",
      "description": "Visual style preferences",
      "properties": {
        "color_scheme": {
          "type": "string",
          "description": "Preferred color palette"
        },
        "animation_style": {
          "type": "string",
          "enum": ["minimal", "dynamic", "cinematic"],
          "default": "dynamic"
        },
        "voice_style": {
          "type": "string",
          "enum": ["natural", "energetic", "calm", "authoritative"],
          "description": "Voice characteristics for narration"
        }
      }
    },
    "assets": {
      "type": "object",
      "description": "Optional pre-existing assets to use",
      "properties": {
        "background_music": {
          "type": "string",
          "format": "uri",
          "description": "URI to background music file"
        },
        "images": {
          "type": "array",
          "items": {
            "type": "string",
            "format": "uri"
          },
          "description": "URIs to image assets"
        },
        "video_clips": {
          "type": "array",
          "items": {
            "type": "string",
            "format": "uri"
          },
          "description": "URIs to video clip assets"
        }
      }
    }
  }
}
```

**Output Schema**:
```json
{
  "type": "object",
  "required": ["video_id", "file_path", "status", "metadata"],
  "properties": {
    "video_id": {
      "type": "string",
      "format": "uuid",
      "description": "Unique identifier for the generated video"
    },
    "file_path": {
      "type": "string",
      "description": "Path to the generated video file (local or storage URI)"
    },
    "status": {
      "type": "string",
      "enum": ["completed", "partial", "failed"],
      "description": "Generation status"
    },
    "video_metadata": {
      "type": "object",
      "required": ["duration_seconds", "resolution", "format", "file_size_bytes"],
      "properties": {
        "duration_seconds": {
          "type": "number",
          "description": "Actual video duration"
        },
        "resolution": {
          "type": "string",
          "description": "Actual video resolution"
        },
        "aspect_ratio": {
          "type": "string",
          "description": "Actual aspect ratio"
        },
        "format": {
          "type": "string",
          "description": "Video file format"
        },
        "file_size_bytes": {
          "type": "integer",
          "description": "File size in bytes"
        },
        "frame_rate": {
          "type": "integer",
          "description": "Frames per second"
        },
        "bitrate": {
          "type": "integer",
          "description": "Video bitrate in bits per second"
        }
      }
    },
    "quality_metrics": {
      "type": "object",
      "properties": {
        "visual_quality_score": {
          "type": "number",
          "minimum": 0.0,
          "maximum": 1.0,
          "description": "Subjective visual quality assessment"
        },
        "audio_quality_score": {
          "type": "number",
          "minimum": 0.0,
          "maximum": 1.0,
          "description": "Audio quality assessment"
        },
        "brand_alignment_score": {
          "type": "number",
          "minimum": 0.0,
          "maximum": 1.0,
          "description": "Alignment with persona visual identity"
        }
      }
    },
    "metadata": {
      "type": "object",
      "required": ["execution_time_ms", "generation_method"],
      "properties": {
        "execution_time_ms": {
          "type": "integer",
          "description": "Time taken to generate video in milliseconds"
        },
        "generation_method": {
          "type": "string",
          "enum": ["api", "local_rendering", "hybrid"],
          "description": "Method used for video generation"
        },
        "api_provider": {
          "type": "string",
          "description": "Video generation API provider (if applicable)"
        },
        "cost_estimate": {
          "type": "object",
          "properties": {
            "amount": {
              "type": "number",
              "description": "Estimated cost amount"
            },
            "currency": {
              "type": "string",
              "description": "Currency code (e.g., USD, ETH)"
            }
          }
        },
        "warnings": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "description": "Non-fatal warnings during generation"
        }
      }
    }
  }
}
```

**Failure Modes**:

1. **Script Not Found**
   - **Condition**: script_id does not exist in database or script is not approved
   - **Output**: Returns error with `status: "failed"` and error message
   - **Handling**: Worker reports to Planner, which may need to regenerate script or correct script_id

2. **Video Generation API Failure**
   - **Condition**: External video generation service (Runway, Synthesia, etc.) is unavailable or returns errors
   - **Output**: Returns error with API failure details in metadata
   - **Handling**: Worker retries with exponential backoff, or falls back to alternative provider if configured

3. **Platform Specification Mismatch**
   - **Condition**: Video spec violates platform requirements (e.g., duration too long, unsupported aspect ratio)
   - **Output**: Returns error with specific validation failures
   - **Handling**: Worker rejects task, Planner adjusts video_spec and retries

4. **Insufficient Resources**
   - **Condition**: Local rendering fails due to insufficient compute resources (memory, GPU, disk space)
   - **Output**: Returns error with resource constraint details
   - **Handling**: Worker reports to Planner, which may queue task for later or use cloud-based generation

5. **Quality Threshold Not Met**
   - **Condition**: Generated video fails quality checks (visual quality, audio quality, brand alignment below thresholds)
   - **Output**: Returns `status: "partial"` with quality_metrics indicating failures
   - **Handling**: Judge may reject output and request retry, or Worker may attempt regeneration with adjusted parameters

6. **File Storage Failure**
   - **Condition**: Video file cannot be saved to storage (disk full, permission error, network failure)
   - **Output**: Returns error with storage failure details
   - **Handling**: Worker retries storage operation, or reports to Planner for alternative storage location

---

### 3. skill_publish_content

**Purpose**: Publishes approved video content to social media platforms with appropriate metadata, scheduling, and platform-specific optimizations. This skill handles the final step of content distribution.

**Agent Role**: Worker (Publishing Worker)

**Input Schema**:
```json
{
  "type": "object",
  "required": ["video_id", "platform", "judge_approval_id"],
  "properties": {
    "video_id": {
      "type": "string",
      "format": "uuid",
      "description": "UUID of the approved video to publish"
    },
    "platform": {
      "type": "string",
      "enum": ["youtube", "tiktok", "twitter", "instagram"],
      "description": "Target platform for publishing"
    },
    "judge_approval_id": {
      "type": "string",
      "format": "uuid",
      "description": "UUID of the Judge approval record (required for publishing)"
    },
    "publishing_metadata": {
      "type": "object",
      "required": ["title", "description"],
      "properties": {
        "title": {
          "type": "string",
          "maxLength": 100,
          "description": "Video title (platform-specific length limits apply)"
        },
        "description": {
          "type": "string",
          "maxLength": 5000,
          "description": "Video description (platform-specific length limits apply)"
        },
        "tags": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "maxItems": 50,
          "description": "Content tags/hashtags"
        },
        "category": {
          "type": "string",
          "description": "Content category (platform-specific)"
        },
        "thumbnail_path": {
          "type": "string",
          "description": "Path to custom thumbnail image (optional)"
        },
        "visibility": {
          "type": "string",
          "enum": ["public", "unlisted", "private"],
          "default": "public",
          "description": "Content visibility setting"
        }
      }
    },
    "scheduling": {
      "type": "object",
      "description": "Optional scheduling configuration",
      "properties": {
        "publish_at": {
          "type": "string",
          "format": "date-time",
          "description": "ISO 8601 timestamp for scheduled publication (future date)"
        },
        "timezone": {
          "type": "string",
          "description": "Timezone for scheduled publication (e.g., 'America/New_York')"
        }
      }
    },
    "platform_specific": {
      "type": "object",
      "description": "Platform-specific publishing options",
      "additionalProperties": true,
      "properties": {
        "youtube": {
          "type": "object",
          "properties": {
            "playlist_ids": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "captions": {
              "type": "boolean",
              "default": true
            }
          }
        },
        "tiktok": {
          "type": "object",
          "properties": {
            "duet_allowed": {
              "type": "boolean",
              "default": true
            },
            "stitch_allowed": {
              "type": "boolean",
              "default": true
            }
          }
        }
      }
    }
  }
}
```

**Output Schema**:
```json
{
  "type": "object",
  "required": ["publishing_event_id", "status", "platform_post_id"],
  "properties": {
    "publishing_event_id": {
      "type": "string",
      "format": "uuid",
      "description": "Unique identifier for this publishing event"
    },
    "status": {
      "type": "string",
      "enum": ["published", "scheduled", "failed"],
      "description": "Publishing status"
    },
    "platform_post_id": {
      "type": "string",
      "description": "Platform-specific post identifier (e.g., YouTube video ID, TikTok video ID)"
    },
    "platform_url": {
      "type": "string",
      "format": "uri",
      "description": "Public URL to the published content"
    },
    "published_at": {
      "type": "string",
      "format": "date-time",
      "description": "ISO 8601 timestamp when content was published (or scheduled publication time)"
    },
    "metadata": {
      "type": "object",
      "required": ["execution_time_ms", "platform_response"],
      "properties": {
        "execution_time_ms": {
          "type": "integer",
          "description": "Time taken to publish in milliseconds"
        },
        "platform_response": {
          "type": "object",
          "description": "Raw response from platform API",
          "additionalProperties": true
        },
        "rate_limit_info": {
          "type": "object",
          "properties": {
            "remaining_requests": {
              "type": "integer",
              "description": "Remaining API requests in current window"
            },
            "reset_at": {
              "type": "string",
              "format": "date-time",
              "description": "When rate limit resets"
            }
          }
        },
        "warnings": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "description": "Non-fatal warnings during publishing"
        }
      }
    }
  }
}
```

**Failure Modes**:

1. **Judge Approval Missing**
   - **Condition**: judge_approval_id is invalid, missing, or approval was revoked
   - **Output**: Returns error with `status: "failed"` indicating missing approval
   - **Handling**: Worker rejects task immediately. Publishing requires valid Judge approval per governance rules.

2. **Platform API Failure**
   - **Condition**: Social platform API is unavailable, returns errors, or rate limits exceeded
   - **Output**: Returns error with platform error details and rate limit information
   - **Handling**: Worker retries with exponential backoff (respecting rate limits), or queues for later if rate limited

3. **Authentication Failure**
   - **Condition**: Platform API credentials are invalid, expired, or revoked
   - **Output**: Returns authentication error
   - **Handling**: Worker reports to Planner, which escalates to human for credential refresh

4. **Content Policy Violation**
   - **Condition**: Platform rejects content due to policy violations (e.g., inappropriate content, copyright issues)
   - **Output**: Returns error with policy violation details
   - **Handling**: Worker reports to Judge and Planner. Content may need revision or human review.

5. **Metadata Validation Failure**
   - **Condition**: Publishing metadata violates platform requirements (e.g., title too long, invalid tags, unsupported category)
   - **Output**: Returns validation error with specific field violations
   - **Handling**: Worker rejects task, Planner adjusts metadata and retries

6. **Video File Not Found**
   - **Condition**: Video file referenced by video_id is missing or inaccessible
   - **Output**: Returns error indicating file not found
   - **Handling**: Worker reports to Planner, which may need to regenerate video or correct file path

7. **Scheduling Failure**
   - **Condition**: Scheduled publication time is invalid (past date, platform doesn't support scheduling)
   - **Output**: Returns error with scheduling failure details
   - **Handling**: Worker may fall back to immediate publishing, or reports error for Planner to correct schedule

8. **Duplicate Publication**
   - **Condition**: Same video_id already published to same platform (duplicate prevention)
   - **Output**: Returns error indicating duplicate publication attempt
   - **Handling**: Worker rejects task, or returns existing platform_post_id if duplicate is acceptable

---

## Skill Usage Patterns

### Worker Execution Flow

1. **Task Assignment**: Planner assigns task to Worker with skill specification
2. **Skill Invocation**: Worker invokes appropriate skill with task inputs
3. **Execution**: Skill executes using MCP servers for external operations
4. **Output Generation**: Skill returns structured output per schema
5. **Submission to Judge**: Worker submits output to Judge for validation
6. **Routing**: Judge routes based on confidence score and governance rules

### Skill Dependencies

Skills may depend on outputs from other skills:

- `skill_generate_video` depends on approved script (from Script Generation Worker)
- `skill_publish_content` depends on approved video (from Media Generation Worker) and Judge approval
- Skills are designed to be composable within workflows

### Error Propagation

- Skills return structured error responses within output schema
- Workers propagate errors to Planner for replanning
- Judge validates error handling and may request retries
- All errors logged for audit and debugging

---

## Version

**Current Version**: 1.0.0  
**Last Updated**: 2024  
**Status**: Initial specification
