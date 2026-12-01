// Cyber-Purple Terminal + Frosted Glass + Left Vertical Tabs configuration for LibreWolf

// Enable custom userChrome.css and userContent.css
user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);

// Native left-side vertical tabs (LibreWolf / Firefox sidebar revamp)
user_pref("sidebar.revamp", true);
user_pref("sidebar.verticalTabs", true);
user_pref("sidebar.position_start", true);
user_pref("sidebar.visibility", "always-show");

// Compact terminal-friendly UI density
user_pref("browser.compactmode.show", true);
user_pref("browser.uidensity", 1);

// Force dark UI theme for chrome & toolbars (overrides light GTK Adwaita)
user_pref("ui.systemUsesDarkTheme", 1);

// Enable rounded bottom corners and SVG icon context coloring
user_pref("widget.gtk.rounded-bottom-corners.enabled", true);
user_pref("svg.context-properties.content.enabled", true);
