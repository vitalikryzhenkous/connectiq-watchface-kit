import Toybox.Application;
import Toybox.WatchUi;

class CompassApp extends Application.AppBase {

    private var _view = null;

    function initialize() {
        AppBase.initialize();
    }

    function getInitialView() {
        _view = new CompassView();
        return [ _view, new CompassDelegate(_view) ];
    }

    // Called when the user changes settings in Garmin Connect / Connect IQ app
    function onSettingsChanged() {
        if (_view != null) {
            _view.loadSettings();
        }
        WatchUi.requestUpdate();
    }
}

class CompassDelegate extends WatchUi.WatchFaceDelegate {

    private var _view;

    function initialize(view) {
        WatchFaceDelegate.initialize();
        _view = view;
    }

    // The countdown took too long for the sleeping watch: from now on it shows whole minutes there
    function onPowerBudgetExceeded(powerInfo) {
        _view.stopSeconds();
    }
}
