@echo off
rem Session art SoM : Claude Code avec les skills Blender (desactives par defaut, economie de tokens)
cd /d "%~dp0.."
claude --settings .claude\settings.art.json %*
