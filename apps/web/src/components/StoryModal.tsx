"use client";
import { useState } from "react";
import type { Story } from "@/lib/types";

interface StoryModalProps {
  story: Story | null;
  loading: boolean;
  onClose: () => void;
}

export default function StoryModal({
  story,
  loading,
  onClose,
}: StoryModalProps) {
  if (!story && !loading) return null;

  return (
    <div className="story-modal-overlay fixed inset-0 flex items-center justify-center bg-black/50 p-4">
      <div className="max-h-[80vh] w-full max-w-2xl overflow-y-auto rounded-2xl bg-white p-6 shadow-2xl">
        <div className="flex items-start justify-between">
          <h2 className="text-xl font-bold text-heritage-800">
            {loading ? "Generating story..." : `🏛️ ${story?.poi_name}`}
          </h2>
          <button
            onClick={onClose}
            className="rounded-full p-1 text-heritage-400 hover:bg-heritage-100 hover:text-heritage-600"
          >
            ✕
          </button>
        </div>

        {loading ? (
          <div className="mt-8 flex flex-col items-center gap-3">
            <div className="h-8 w-8 animate-spin rounded-full border-4 border-heritage-200 border-t-heritage-500" />
            <p className="text-sm text-heritage-500">
              AI is crafting your heritage story...
            </p>
          </div>
        ) : story ? (
          <div className="mt-4">
            <div className="prose prose-sm max-w-none text-heritage-700">
              {story.story.split("\n").map((p, i) => (
                <p key={i}>{p}</p>
              ))}
            </div>
            {story.sources.length > 0 && (
              <div className="mt-4 rounded-lg bg-heritage-50 p-3">
                <div className="text-xs font-semibold text-heritage-500">
                  📚 Sources
                </div>
                <ul className="mt-1 space-y-1">
                  {story.sources.map((s, i) => (
                    <li key={i} className="text-xs text-heritage-400">
                      {s.startsWith("http") ? (
                        <a
                          href={s}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="underline"
                        >
                          {s}
                        </a>
                      ) : (
                        s
                      )}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        ) : null}
      </div>
    </div>
  );
}
