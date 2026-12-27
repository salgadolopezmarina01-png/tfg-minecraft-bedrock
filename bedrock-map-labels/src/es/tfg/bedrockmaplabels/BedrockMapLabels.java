package es.tfg.bedrockmaplabels;

import java.io.IOException;
import java.io.InputStream;
import java.lang.reflect.Method;
import java.util.HashSet;
import java.util.Set;
import java.util.UUID;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.event.server.MapInitializeEvent;
import org.bukkit.map.MapCanvas;
import org.bukkit.map.MapRenderer;
import org.bukkit.map.MapView;
import org.bukkit.plugin.java.JavaPlugin;

public final class BedrockMapLabels extends JavaPlugin implements Listener {
    private static final int TARGET_MAP_ID = 46;
    private byte[] overlayData = new byte[0];
    private Object floodgateApi;
    private Method isFloodgatePlayer;
    private final Set<UUID> applied = new HashSet<>();

    @Override
    @SuppressWarnings("deprecation")
    public void onEnable() {
        try (InputStream in = getResource("map46_overlay.bin")) {
            if (in == null) {
                getLogger().severe("Falta map46_overlay.bin dentro del JAR.");
                return;
            }
            overlayData = in.readAllBytes();
        } catch (IOException e) {
            getLogger().severe("Error leyendo map46_overlay.bin: " + e.getMessage());
            return;
        }
        if (overlayData.length % 3 != 0) {
            getLogger().severe("Longitud invalida en map46_overlay.bin: " + overlayData.length);
            return;
        }

        initFloodgate();
        getServer().getPluginManager().registerEvents(this, this);

        getServer().getScheduler().runTask(this, () -> {
            MapView view = Bukkit.getMap(TARGET_MAP_ID);
            if (view != null) {
                attachRenderer(view);
            }
        });

        getLogger().info("BedrockMapLabels activo (" + (overlayData.length / 3)
                + " pixeles, floodgate=" + (floodgateApi != null) + ").");
    }

    private void initFloodgate() {
        try {
            Class<?> cls = Class.forName("org.geysermc.floodgate.api.FloodgateApi");
            floodgateApi = cls.getMethod("getInstance").invoke(null);
            isFloodgatePlayer = cls.getMethod("isFloodgatePlayer", UUID.class);
        } catch (Exception e) {
            getLogger().warning("No se pudo enlazar FloodgateApi (" + e.getClass().getSimpleName()
                    + "); usando prefijo '.' como respaldo.");
            floodgateApi = null;
            isFloodgatePlayer = null;
        }
    }

    private boolean isBedrock(Player player) {
        if (floodgateApi != null && isFloodgatePlayer != null) {
            try {
                return Boolean.TRUE.equals(isFloodgatePlayer.invoke(floodgateApi, player.getUniqueId()));
            } catch (Exception ignored) {
                // Respaldo si cambiara la llamada
            }
        }
        return player.getName().startsWith(".");
    }

    @EventHandler
    @SuppressWarnings("deprecation")
    public void onMapInit(MapInitializeEvent event) {
        if (event.getMap().getId() == TARGET_MAP_ID) {
            attachRenderer(event.getMap());
        }
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent event) {
        applied.remove(event.getPlayer().getUniqueId());
    }

    private void attachRenderer(MapView view) {
        for (MapRenderer r : view.getRenderers()) {
            if (r instanceof BedrockOverlayRenderer) {
                return;
            }
        }
        view.addRenderer(new BedrockOverlayRenderer());
        getLogger().info("Overlay contextual adjuntado a map_" + TARGET_MAP_ID
                + " (renderers=" + view.getRenderers().size() + ").");
    }

    private final class BedrockOverlayRenderer extends MapRenderer {
        BedrockOverlayRenderer() {
            super(true);
        }

        @Override
        @SuppressWarnings("deprecation")
        public void render(MapView map, MapCanvas canvas, Player player) {
            if (!isBedrock(player)) {
                return;
            }
            if (!applied.add(player.getUniqueId())) {
                return;
            }
            for (int i = 0; i < overlayData.length; i += 3) {
                int x = overlayData[i] & 0xFF;
                int y = overlayData[i + 1] & 0xFF;
                byte color = overlayData[i + 2];
                canvas.setPixel(x, y, color);
            }
            getLogger().info("Overlay aplicado a Bedrock: " + player.getName());
        }
    }
}