package pe.phoenix.snow;

import java.util.concurrent.ThreadLocalRandom;
import org.powernukkitx.Player;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.ParticleEffect;
import org.powernukkitx.math.Vector3;
import org.powernukkitx.plugin.PluginBase;

/** Keeps native precipitation on and can supply visible flakes near outdoor players. */
public final class PhoenixSnow extends PluginBase {
    private String world;
    private boolean particles;
    private int tick;

    @Override
    public void onEnable() {
        saveDefaultConfig();
        world = getConfig().getString("world", "world");
        particles = getConfig().getBoolean("particle-fallback", true);
        getServer().getScheduler().scheduleRepeatingTask(this, this::updateSnow, 6);
    }

    private void updateSnow() {
        // Re-send after chunk loads and dimension changes. Don't touch other worlds.
        boolean refresh = (tick++ % 17) == 0;
        for (Level level : getServer().getLevels().values()) {
            if (level.getDimension() != 0 || !world.equals(level.getFolderName())) continue;
            if (refresh) {
                if (!level.isRaining()) level.setRaining(true);
                if (level.isThundering()) level.setThundering(false);
            }
            for (Player player : level.getPlayers().values()) {
                if (!player.isOnline()) continue;
                if (refresh) level.sendWeather(player);
                if (particles) showFlakes(level, player);
            }
        }
    }

    private void showFlakes(Level level, Player player) {
        Vector3 head = new Vector3(player.getX(), player.getY() + 1.65, player.getZ());
        if (!level.isChunkLoaded(head.getFloorX() >> 4, head.getFloorZ() >> 4)
                || !level.canBlockSeeSky(head)) return;
        ThreadLocalRandom random = ThreadLocalRandom.current();
        for (int i = 0; i < 18; ++i) {
            Vector3 flake = head.add(random.nextDouble(-13.0, 13.0),
                    random.nextDouble(-0.5, 7.0), random.nextDouble(-13.0, 13.0));
            if (level.isChunkLoaded(flake.getFloorX() >> 4, flake.getFloorZ() >> 4)
                    && level.canBlockSeeSky(flake)) {
                // Built-in Bedrock effect, no pack needed; don't broadcast to the whole level.
                level.addParticleEffect(flake, ParticleEffect.SNOWFLAKE, -1L, null, player);
            }
        }
    }
}
