use super::*;
fn rect(x:f32,y:f32,width:f32,height:f32)->Rectangle{Rectangle{x,y,width,height}}
fn scene()->Renderer {
 let mut r=Renderer::new(Font::DEFAULT,Pixels(16.0));
 let (layer,_)=r.layers.current_mut();layer.bounds=rect(0.0,0.0,80.0,60.0);
 layer.draw_quad(renderer::Quad{bounds:rect(5.75,5.75,20.0,20.0),..Default::default()},Color::from_rgba(0.7,0.13,0.43,0.67).into(),Transformation::IDENTITY);r
}
#[test]
fn f0_bounding_restoration_matches_original_aa_edge() {
 let mut a=tiny_skia::Pixmap::new(80,60).unwrap();a.fill(tiny_skia::Color::from_rgba8(17,37,73,181));let mut b=a.clone();
 let mut ma=tiny_skia::Mask::new(80,60).unwrap();let mut mb=ma.clone();let v=Viewport::with_physical_size(Size::new(80,60),1.0);
 let damage=[rect(5.75,5.75,20.0,20.0),rect(65.25,45.25,5.0,5.0)];let bg=Color::from_rgb(0.91,0.92,0.93);
 scene().draw_grouped(&mut a.as_mut(),&mut ma,&v,&damage,bg);scene().draw(&mut b.as_mut(),&mut mb,&v,&damage,bg);
 let diff=a.data().chunks_exact(4).zip(b.data().chunks_exact(4)).filter(|(x,y)|x!=y).count();
 eprintln!("F0_REPAINT_AA_EDGE diff_pixels={diff}");assert!(a.data()==b.data(),"full buffer differs at AA edge pixels={diff}");
}
