package com.cliniq.app;

import android.Manifest;
import android.content.pm.PackageManager;
import android.os.Bundle;
import android.webkit.PermissionRequest;
import android.webkit.WebChromeClient;

import androidx.annotation.NonNull;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;

import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    private static final int CAMERA_MIC_REQUEST_CODE = 6001;
    private static final String[] CAMERA_MIC_PERMISSIONS = {
        Manifest.permission.CAMERA, Manifest.permission.RECORD_AUDIO
    };

    // Android's WebView never surfaces a system permission prompt for
    // getUserMedia() (used by the embedded Jitsi video call) on its own --
    // the host app has to intercept onPermissionRequest, obtain the runtime
    // permissions itself, then explicitly grant them to the WebView.
    private PermissionRequest pendingWebViewRequest;

    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        bridge.getWebView().setWebChromeClient(new WebChromeClient() {
            @Override
            public void onPermissionRequest(final PermissionRequest request) {
                runOnUiThread(() -> {
                    if (hasCameraMicPermissions()) {
                        request.grant(request.getResources());
                    } else {
                        pendingWebViewRequest = request;
                        ActivityCompat.requestPermissions(
                            MainActivity.this, CAMERA_MIC_PERMISSIONS, CAMERA_MIC_REQUEST_CODE
                        );
                    }
                });
            }
        });
    }

    private boolean hasCameraMicPermissions() {
        for (String permission : CAMERA_MIC_PERMISSIONS) {
            if (ContextCompat.checkSelfPermission(this, permission) != PackageManager.PERMISSION_GRANTED) {
                return false;
            }
        }
        return true;
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, @NonNull String[] permissions, @NonNull int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode != CAMERA_MIC_REQUEST_CODE || pendingWebViewRequest == null) {
            return;
        }
        if (hasCameraMicPermissions()) {
            pendingWebViewRequest.grant(pendingWebViewRequest.getResources());
        } else {
            pendingWebViewRequest.deny();
        }
        pendingWebViewRequest = null;
    }
}
