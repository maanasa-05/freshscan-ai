import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Camera, Upload, Leaf, Zap, Shield, Eye } from 'lucide-react';
import { Button } from '../components/Button';

export const Home: React.FC = () => {
  const navigate = useNavigate();

  const features = [
    { icon: <Leaf size={24} />, title: 'AI Classification', desc: 'Instantly identify 8+ types of fruits and vegetables' },
    { icon: <Eye size={24} />, title: 'Visual Maturity', desc: 'Advanced ripeness detection for selected produce' },
    { icon: <Zap size={24} />, title: 'Fast Analysis', desc: 'Get results in milliseconds powered by advanced ML' },
    { icon: <Shield size={24} />, title: 'Privacy-friendly', desc: 'Your images are processed securely without being stored' },
  ];

  return (
    <div style={{ padding: '2rem 0' }}>
      <div style={{ textAlign: 'center', maxWidth: '800px', margin: '0 auto 4rem' }}>
        <h1 style={{ fontSize: '4rem', fontWeight: 700, marginBottom: '1.5rem', lineHeight: 1.1 }}>
          Smart Produce <br />
          <span className="text-gradient">Analysis AI</span>
        </h1>
        <p style={{ fontSize: '1.25rem', color: 'var(--text-secondary)', marginBottom: '3rem' }}>
          Instantly classify fruits and vegetables and detect ripeness levels using advanced computer vision.
        </p>
        
        <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center' }}>
          <Button onClick={() => navigate('/scan')} style={{ padding: '1rem 2rem', fontSize: '1.125rem' }}>
            <Camera size={20} /> Scan with Camera
          </Button>
          <Button onClick={() => navigate('/scan?mode=upload')} variant="secondary" style={{ padding: '1rem 2rem', fontSize: '1.125rem' }}>
            <Upload size={20} /> Upload Image
          </Button>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '1.5rem', marginBottom: '4rem' }}>
        {features.map((feature, i) => (
          <div key={i} className="glass-panel" style={{ padding: '2rem' }}>
            <div style={{ color: 'var(--primary)', marginBottom: '1rem', background: 'var(--primary-glow)', display: 'inline-flex', padding: '0.75rem', borderRadius: '12px' }}>
              {feature.icon}
            </div>
            <h3 style={{ marginBottom: '0.5rem', fontSize: '1.125rem' }}>{feature.title}</h3>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>{feature.desc}</p>
          </div>
        ))}
      </div>

      <div className="glass-panel-elevated" style={{ padding: '3rem', textAlign: 'center', borderRadius: '24px' }}>
        <h2 style={{ marginBottom: '1rem', fontSize: '1.5rem' }}>Supported Categories</h2>
        <p style={{ color: 'var(--text-secondary)', marginBottom: '2rem' }}>Our AI is trained to recognize a wide variety of produce</p>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '1rem', justifyContent: 'center' }}>
          {['Apple', 'Banana (Ripeness)', 'Mango (Ripeness)', 'Orange', 'Tomato (Ripeness)', 'Potato', 'Onion', 'Capsicum'].map(cat => (
            <span key={cat} style={{ background: 'var(--bg-surface)', padding: '0.5rem 1rem', borderRadius: '20px', fontSize: '0.875rem', border: '1px solid var(--border)' }}>
              {cat}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
};
