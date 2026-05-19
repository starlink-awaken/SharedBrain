---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Discord Community Setup

Guide for setting up the SharedBrain B-OS Discord community server.

## Server Structure

### Categories

```
📢 INFORMATION
├── #welcome
├── #rules
├── #announcements
├── #introductions

💬 DISCUSSION
├── #general
├── #help-support
├── #showcase
├── #random

🔧 DEVELOPMENT
├── #sdk-discussion
├── #plugin-dev
├── #api-questions
├── #code-review

🎓 RESOURCES
├── #documentation
├── #tutorials
├── #plugin-showcase

🔔 PLUGINS
├── #plugin-announcements
├── #plugin-requests
├── #plugin-support
├── #official-plugins
├── #community-plugins

🤝 CONTRIBUTING
├── #contributors
├── #good-first-issue
├── #dev-updates

🎙️ VOICE
├── General Voice
├── Pair Programming
├── Office Hours
```

## Channel Descriptions

### Information
- **#welcome** - Welcome message with server rules and getting started guide
- **#rules** - Community guidelines and code of conduct
- **#announcements** - Official B-OS announcements and releases
- **#introductions** - New member introductions

### Discussion
- **#general** - General community chat
- **#help-support** - Help requests and technical support
- **#showcase** - Share projects using B-OS
- **#random** - Off-topic discussions

### Development
- **#sdk-discussion** - Discuss the Plugin SDK
- **#plugin-dev** - Plugin development help and discussion
- **#api-questions** - Questions about B-OS APIs
- **#code-review** - Request code reviews for plugins

### Resources
- **#documentation** - Links and discussion about docs
- **#tutorials** - Community tutorials and guides
- **#plugin-showcase** - Featured plugins with demos

### Plugins
- **#plugin-announcements** - New plugin releases
- **#plugin-requests** - Request new plugins
- **#plugin-support** - Support for specific plugins
- **#official-plugins** - Official plugin discussions
- **#community-plugins** - Community plugin discussions

### Contributing
- **#contributors** - Contributor discussion
- **#good-first-issue** - Beginner-friendly issues
- **#dev-updates** - Development updates from core team

## Roles

| Role | Color | Permissions |
|------|-------|-------------|
| @Admin | Red | Full server management |
| @Moderator | Blue | Moderation, manage messages |
| @Core Team | Purple | Represent official team |
| @Contributor | Green | Active contributors |
| @Plugin Dev | Orange | Plugin developers |
| @Early Adopter | Yellow | Early community members |

## Bot Integrations

### Required Bots

1. **Carl-bot**
   - Reaction roles
   - Automod
   - Welcome messages

2. **GitHub Bot**
   - GitHub notifications
   - Issue/PR tracking
   - Release announcements

3. **Dyno**
   - Moderation logs
   - Custom commands
   - Role management

### Custom Commands

```
!sdk - Link to SDK documentation
!plugins - Link to plugin directory
!docs - Link to main documentation
!template - Link to plugin template
!pypi - Link to PyPI packages
```

## Welcome Message

```
Welcome to SharedBrain B-OS Community! 🧠

B-OS is an organic, self-evolving AI operating system with a plugin ecosystem.

**Getting Started:**
• Read the rules in #rules
• Introduce yourself in #introductions
• Check out #documentation for resources
• Join #general for community chat

**Plugin Development:**
• Install SDK: `pip install bos-plugin-sdk`
• Create plugin: `bos-plugin init my-plugin`
• Share in #plugin-dev for feedback

**Need Help?**
• #help-support for technical questions
• #api-questions for API help

Happy building! 🚀
```

## Moderation Guidelines

### AutoMod Rules

1. **Spam Protection**
   - Max 5 messages per 10 seconds
   - Block repeated identical messages
   - Block excessive caps (70%+)

2. **Content Filtering**
   - Block commonly flagged words
   - Flag Discord invites (manual review)
   - Delete suspicious links

3. **Raid Protection**
   - Verification level: Medium
   - Account age requirement: 5 minutes
   - Auto-kick suspicious patterns

### Moderator Actions

| Violation | Action |
|-----------|--------|
| Minor spam | Warning + 1h mute |
| Repeated spam | 1d timeout |
| Harassment | 7d ban |
| Malicious links | Permanent ban |
| Off-topic (minor) | Gentle redirect |
| Off-topic (repeated) | 1h mute |

## Events

### Weekly Schedule

| Day | Event | Channel | Time (UTC) |
|-----|-------|---------|------------|
| Monday | Office Hours | #office-hours | 16:00 |
| Wednesday | Plugin Demo | #plugin-showcase | 18:00 |
| Friday | Community Catch-up | #general | 17:00 |

### Monthly Events

- **New Release Party** - Celebrate new B-OS versions
- **Plugin Spotlight** - Featured community plugin presentation
- **Hackathon** - Plugin development competition

## Growth Strategy

### Phase 1: Foundation (Month 1)
- [ ] Set up server structure
- [ ] Configure bots and automations
- [ ] Invite core contributors
- [ ] Create initial content

### Phase 2: Growth (Months 2-3)
- [ ] Announce on social media
- [ ] Partner with AI communities
- [ ] Host first plugin showcase
- [ ] Reach 500 members

### Phase 3: Engagement (Months 4-6)
- [ ] Regular community events
- [ ] Plugin hackathon
- [ ] Ambassador program
- [ ] Reach 2000 members

## Resources

- **Invite Link:** https://discord.gg/sharedbrain (example)
- **Widget:** Enabled
- **Vanity URL:** discord.gg/sharedbrain (when eligible)
