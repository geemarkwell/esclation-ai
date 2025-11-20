import { type RouteConfig, index, route } from "@react-router/dev/routes";

export default [
  index("routes/home.tsx"),
  route("urgency-board", "routes/urgency-board.tsx"),
] satisfies RouteConfig;
