/* Mock Home Assistant for the demo page: example lights, areas and websocket answers. */
(function () {
  const q = new URLSearchParams(location.search);
  const dark = q.get("theme") === "dark";
  const empty = q.get("empty") === "1";
  if (dark) document.body.classList.add("dark");
  const now = Date.now() / 1000;
  const states = {
    "light.lounge_lamp": { state: "on", attributes: { friendly_name: "Lounge Lamp", brightness: 204, color_mode: "color_temp", color_temp_kelvin: 2700, effect_list: ["off", "candle", "fire", "sparkle"] } },
    "light.desk_strip": { state: "on", attributes: { friendly_name: "Desk Strip", brightness: 102, color_mode: "xy", rgb_color: [255, 40, 160], effect: "candle", effect_list: ["off", "candle", "fire", "prism", "sparkle", "opal"] } },
    "light.garden_spots": { state: "off", attributes: { friendly_name: "Garden Spots" } },
    "light.studio_group": { state: "on", attributes: { friendly_name: "Studio Group with a really long name for testing", brightness: 255, color_mode: "brightness" } },
    "light.porch": { state: "unavailable", attributes: { friendly_name: "Porch" } },
    "light.kitchen_island": { state: "off", attributes: { friendly_name: "Kitchen Island" } },
    "light.kitchen_spots": { state: "off", attributes: { friendly_name: "Kitchen Spots" } },
    "light.hall_ceiling": { state: "off", attributes: { friendly_name: "Hall Ceiling" } },
  };
  const areas = { lounge: { name: "Lounge" }, garden: { name: "Garden" }, studio: { name: "Studio" }, kitchen: { name: "Kitchen" } };
  const entities = {
    "light.lounge_lamp": { area_id: "lounge" }, "light.desk_strip": { area_id: "studio" }, "light.garden_spots": { area_id: "garden" },
    "light.studio_group": { area_id: "studio" }, "light.kitchen_island": { area_id: "kitchen" }, "light.kitchen_spots": { area_id: "kitchen" },
  };
  const lights = empty ? [] : [
    { subentry_id: "s1", name: "lounge_lamp", entity_id: "light.lounge_lamp", kind: "auto", transition: 0.4, feedback: true, last_value: "201002700", effects: ["candle", "fire", "sparkle"], has_effects: true, effect: null, tempo: null },
    { subentry_id: "s2", name: "desk", entity_id: "light.desk_strip", kind: "color", transition: 0.4, feedback: true, last_value: "40000100", effects: ["candle", "fire", "prism", "sparkle", "opal"], has_effects: true, effect: "candle", tempo: 40 },
    { subentry_id: "s3", name: "garden_spots", entity_id: "light.garden_spots", kind: "dimmer", transition: 1.5, feedback: false, last_value: "0" },
    { subentry_id: "s4", name: "studio_group_with_a_long_loxone_name_x", entity_id: "light.studio_group", kind: "switch", transition: 0, feedback: true, last_value: null },
    { subentry_id: "s5", name: "porch", entity_id: "light.porch", kind: "auto", transition: 0.4, feedback: true, last_value: "1" },
  ];
  const log = [
    { time: now - 4, via: "udp", status: "ok", text: "lounge_lamp;201002700" },
    { time: now - 5, via: "feedback", status: "sent", text: "lounge_lamp;201002700" },
    { time: now - 40, via: "http", status: "ok", text: "desk;40000100" },
    { time: now - 90, via: "udp", status: "unknown_name", text: "kitchen" },
    { time: now - 300, via: "udp", status: "other_sender", text: "192.0.2.99" },
    { time: now - 4000, via: "test", status: "ok", text: "garden_spots;0" },
  ];
  const bridge = {
    entry_id: "e1", title: "Miniserver 192.0.2.10", miniserver: "192.0.2.10", prefix: "LB",
    transport: { receive_udp: true, receive_port: 7010, listen_host: "192.0.2.20", receive_http: true, http_only_miniserver: true, feedback_udp: true, feedback_port: 7011, feedback_interval: 0.3, feedback_own: false },
    stats: { received: 128, applied: 121, feedback: 96, rejected: { unknown_name: 3, other_sender: 1 }, last_command: "lounge_lamp → turn_on" },
    lights, log,
    effect_table: [[10, "sparkle"], [20, "glisten"], [30, "candle"], [40, "fire"], [50, "opal"], [60, "prism"], [70, "underwater"], [80, "cosmos"], [90, "sunbeam"], [100, "enchant"]].map(([value, effect]) => ({ value, effect })),
  };
  const second = JSON.parse(JSON.stringify(bridge)); second.entry_id = "e2"; second.title = "Miniserver 192.0.2.11"; second.miniserver = "192.0.2.11"; second.lights = [];
  const calls = (window.WS_CALLS = []);
  window.MOCK_HASS = {
    language: q.get("lang") || "en",
    themes: { darkMode: dark },
    states, areas, entities, devices: {},
    callWS: async (msg) => {
      calls.push(msg);
      const t = msg.type.split("/").slice(1).join("/");
      if (t === "state") return { version: "0.2.0", bridges: q.get("two") === "1" ? [bridge, second] : [bridge] };
      if (t === "suggestions") return { items: [
        { entity_id: "light.kitchen_island", name: "kitchen_island", label: "Kitchen Island", area: "Kitchen" },
        { entity_id: "light.kitchen_spots", name: "kitchen_spots", label: "Kitchen Spots", area: "Kitchen" },
        { entity_id: "light.hall_ceiling", name: "hall_ceiling", label: "Hall Ceiling", area: "" },
      ] };
      if (t === "light/save") return msg.name === "taken" ? { ok: false, errors: { name: "name_taken" } } : { ok: true, errors: {} };
      if (t === "light/add_many") return { added: msg.items, failed: [] };
      if (t === "light/delete" || t === "test") return { ok: true };
      if (t === "send_state") return { ok: true, value: 201002700 };
      if (t === "import") return msg.text.trim().startsWith("{") ? { ok: true, items: [
        { name: "lounge_lamp", hue_ref: "1f2e…0001", entity_id: "light.lounge_lamp", match: "id", exists: true },
        { name: "kitchen", hue_ref: "Kitchen Island", entity_id: "light.kitchen_island", match: "name", exists: false },
        { name: "hall", hue_ref: "abc", entity_id: "", match: "none", exists: false },
      ] } : { ok: false, error: "not_json", items: [] };
      if (t === "templates") return { names: lights.map((l) => l.name), base_url: "http://192.0.2.20:8123", webhook_path: "/api/webhook/0123456789abcdef0123456789abcdef",
        virtual_out_http_xml: "<VirtualOut/>", virtual_out_udp_xml: "<VirtualOut/>", virtual_in_udp_xml: "<VirtualInUdp/>" };
      throw new Error("unknown " + msg.type);
    },
  };
})();
