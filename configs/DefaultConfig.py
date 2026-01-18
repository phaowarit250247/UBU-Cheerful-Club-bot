import configparser

config = configparser.ConfigParser()
config.read('config.ini')


# Remove quotes if present (for backward compatibility)
def strip_quotes(val):
	if val.startswith('"') and val.endswith('"'):
		return val[1:-1]
	return val

DISCORD_OWNER_ID = strip_quotes(config['DEFAULT']['discord_owner_id'])
DISCORD_SDK = strip_quotes(config['DEFAULT']['discord_sdk'])
GEMINI_SDK = strip_quotes(config['DEFAULT']['gemini_sdk'])
