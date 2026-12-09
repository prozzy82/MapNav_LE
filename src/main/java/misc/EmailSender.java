/*
 * EmailSender (a.k.a. "Coordinates for sending") - shows the current
 * coordinates in a copyable TextBox.
 *
 * Renamed conceptually from "send by email" to "show coordinates for the
 * user to copy". The user opens this view, sees the coordinates, copies
 * them via the system "Functions -> Copy" menu, and pastes them into
 * whatever app they want (mail, SMS, chat, n8n form, etc.).
 *
 * The TextBox contains only the coordinates:
 *   59.922760,30.307800
 *
 * No Google Maps / OSM links, no subject line, no recipient address.
 * The user wanted a minimal view with just the coordinates.
 *
 * On Nokia S40 the TextBox's "Functions" softkey has a "Copy" item that
 * copies the whole field content to the clipboard.
 *
 * The coordinates are taken either from a live GPS fix
 * (GPSReader.LATITUDE / LONGITUDE) or, when GPS is not bound, from the
 * centre of the visible map (MapCanvas.reallat / reallon) - the same
 * fallback logic as the existing SMS coordinate sender.
 */
package misc;

import RPMap.MapCanvas;
import RPMap.MapUtil;
import gpspack.GPSReader;
import javax.microedition.lcdui.AlertType;
import javax.microedition.lcdui.Command;
import javax.microedition.lcdui.CommandListener;
import javax.microedition.lcdui.Displayable;
import javax.microedition.lcdui.TextBox;
import javax.microedition.lcdui.TextField;
import lang.Lang;
import lang.LangHolder;

public class EmailSender implements CommandListener {

    private Displayable backScreen;
    private TextBox box;
    private Command copyCmd;
    private Command backCmd;

    /**
     * Show a TextBox with the current coordinates only.
     *
     * @param backScreen Displayable to return to when the user presses Back
     */
    public static void showCoords(Displayable backScreen) {
        EmailSender es = new EmailSender(backScreen);
        es.show();
    }

    /** Backward-compatible overload - recipient and userBody are ignored. */
    public static void sendCoords(String recipient, String userBody, Displayable backScreen) {
        showCoords(backScreen);
    }

    /** Backward-compatible overload - userBody is ignored. */
    public static void sendCoords(String userBody, Displayable backScreen) {
        showCoords(backScreen);
    }

    private EmailSender(Displayable backScreen) {
        this.backScreen = backScreen;
    }

    private void show() {
        // ---- 1. Decide which coordinates to show ---------------------------
        double lat, lon;
        if (MapCanvas.gpsBinded && GPSReader.NUM_SATELITES > 0) {
            lat = GPSReader.LATITUDE;
            lon = GPSReader.LONGITUDE;
        } else {
            lat = MapCanvas.reallat;
            lon = MapCanvas.reallon;
        }
        // Truncate to 6 decimal places, the same trick used by the SMS sender
        String latStr = String.valueOf(((int) (lat * 1000000)) / 1000000.);
        String lonStr = String.valueOf(((int) (lon * 1000000)) / 1000000.);

        // ---- 2. Show ONLY the coordinates in a TextBox --------------------
        // Plain "lat,lon" - no URLs, no subject. The user copies the text via
        // the system "Functions -> Copy" menu and pastes into whatever app.
        String text = latStr + "," + lonStr;

        box = new TextBox(LangHolder.getString(Lang.sendcemail),
                text, 64, TextField.ANY);

        copyCmd = new Command(LangHolder.getString(Lang.copy),
                Command.ITEM, 1);
        backCmd = new Command(LangHolder.getString(Lang.back),
                Command.BACK, 2);
        box.addCommand(copyCmd);
        box.addCommand(backCmd);
        box.setCommandListener(this);

        MapCanvas.setCurrent(box);
    }

    public void commandAction(Command c, Displayable d) {
        if (c == backCmd) {
            MapCanvas.setCurrent(backScreen);
        } else if (c == copyCmd) {
            // On Nokia S40 we cannot programmatically copy text to the
            // clipboard from a MIDlet (no public clipboard API in MIDP 2.0).
            // The "Copy" item in the system Functions menu (bottom-left
            // softkey while the TextBox has focus) is the standard way to
            // copy on S40. We just inform the user how to do it.
            MapCanvas.showmsg(LangHolder.getString(Lang.info),
                    LangHolder.getString(Lang.copyhint),
                    AlertType.INFO,
                    box);
        }
    }
}
