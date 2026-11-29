#!/bin/sh
#
#   rc.d script of lite-addon-homebrew (MIT). Linked as /usr/local/etc/config/rc.d/homebrew.
#   The addon runs no process: start and stop do nothing. The device data it carries is put in
#   place by the system (the manifest's "devices" block), not by this script.
#

ADDON=homebrew
NAME="Homebrew"
ADDON_DIR=/usr/local/addons/$ADDON

VERSION_ADDON=unknown
[ -r $ADDON_DIR/versions ] && . $ADDON_DIR/versions

case "$1" in
    init|start|stop|restart) ;;
    status)
        printf '{"schema":1,"running":false,"state":"stopped","version":"%s"}\n' "$VERSION_ADDON"
        ;;
    info)
        echo "Info: <div>$NAME: device descriptions and pictures of the homebrew devices (HB-*)</div>"
        echo "Name: $NAME"
        echo "Version: $VERSION_ADDON"
        echo "Operations: uninstall"
        ;;
    uninstall)
        # openccu-lite runs this as the addon's user, then removes the device data's links, the
        # rc.d entry and the www link itself
        rm -rf $ADDON_DIR/rftypes $ADDON_DIR/img $ADDON_DIR/devdb.tcl $ADDON_DIR/devices.json \
            $ADDON_DIR/SOURCE.json $ADDON_DIR/LICENSES $ADDON_DIR/NOTICE.md $ADDON_DIR/www \
            $ADDON_DIR/versions $ADDON_DIR/rc.d
        logger -t $ADDON -p daemon.info "Uninstalled $ADDON"
        ;;
    *) ;;
esac
exit 0
