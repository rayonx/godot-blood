use godot::classes::Polygon2D;
use godot::prelude::*;

struct BenchExtension;

#[gdextension]
unsafe impl ExtensionLibrary for BenchExtension {}

#[derive(GodotClass)]
#[class(init, base = RefCounted)]
struct BenchRust {}

fn position(i: i64, frame: i64) -> Vector2 {
    Vector2::new(
        ((i * 31 + frame * 17) % 1920) as f32,
        ((i * 17 + frame * 31) % 1080) as f32,
    )
}

fn fold(acc: i64, p: Vector2) -> i64 {
    (acc * 31 + p.x as i64 * 1080 + p.y as i64) % 2147483647
}

#[godot_api]
impl BenchRust {
    #[func]
    fn nearest(&self, ticks: i64) -> i64 {
        let n = 1000;
        let mut x = vec![0i64; n];
        let mut y = vec![0i64; n];
        let mut s = 42i64;
        for i in 0..n {
            s = (s * 1103515245 + 12345) % 2147483648;
            x[i] = s % 10000;
            s = (s * 1103515245 + 12345) % 2147483648;
            y[i] = s % 10000;
        }
        let mut acc = 0;
        for _ in 0..ticks {
            for i in 0..n {
                let mut best = 9000000000000;
                let xi = x[i];
                let yi = y[i];
                for j in 0..n {
                    if i != j {
                        let dx = xi - x[j];
                        let dy = yi - y[j];
                        let d = dx * dx + dy * dy;
                        if d < best {
                            best = d;
                        }
                    }
                }
                acc += best;
            }
            for i in 0..n {
                x[i] = (x[i] + (i % 7) as i64 - 3 + 10000) % 10000;
                y[i] = (y[i] + (i % 5) as i64 - 2 + 10000) % 10000;
            }
        }
        acc
    }

    #[func]
    fn nodes(&self, mut parent: Gd<Node>, count: i64, frames: i64) -> i64 {
        let mut children: Vec<Gd<Node2D>> = Vec::with_capacity(count as usize);
        for _ in 0..count {
            let node = Node2D::new_alloc();
            parent.add_child(&node);
            children.push(node);
        }
        for frame in 0..frames {
            for (i, node) in children.iter_mut().enumerate() {
                node.set_position(position(i as i64, frame));
            }
        }
        children
            .iter()
            .fold(0, |acc, node| fold(acc, node.get_position()))
    }

    #[func]
    fn bulk(&self, count: i64, frames: i64) -> i64 {
        let mut polygon = Polygon2D::new_alloc();
        for frame in 0..frames {
            let mut points = PackedVector2Array::new();
            points.resize(count as usize);
            for (i, point) in points.as_mut_slice().iter_mut().enumerate() {
                *point = position(i as i64, frame);
            }
            polygon.set_polygon(&points);
        }
        let acc = polygon
            .get_polygon()
            .as_slice()
            .iter()
            .fold(0, |acc, p| fold(acc, *p));
        polygon.free();
        acc
    }
}
